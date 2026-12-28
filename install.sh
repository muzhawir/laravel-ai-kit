#!/usr/bin/env bash
#
# Install, update, or uninstall Laravel AI Kit. Run from the root of a Laravel project.

set -euo pipefail

readonly REPO_URL='https://github.com/muzhawir/laravel-ai-kit.git'

# The clone stays out of .ai: Git cannot track files inside another repository,
# and the project's own rules in .ai/rules belong in the project's history.
readonly KIT_DIR='.ai-kit'
readonly KIT_IGNORES=("/$KIT_DIR" /.ai/guidelines /.ai/skills)
readonly GENERATED_IGNORES=(/.agents /.claude /AGENTS.md /CLAUDE.md)

usage() {
    cat <<'EOF'
Usage: install.sh [version]
       install.sh --uninstall

Installs Laravel AI Kit into .ai-kit, or updates it when it is already there,
links it into .ai, then runs boost:update. Run it from the root of a Laravel
project.

  version       Tag or branch to use (e.g. 1.0.0, main).
                Default: main on install, the current branch or tag on update.
  --uninstall   Remove the kit and its links, then run boost:update.
                .ai/rules and your other files stay.
EOF
}

info() { printf '==> %s\n' "$*"; }

fail() {
    printf 'Error: %s\n' "$*" >&2
    exit 1
}

kit_git() { git -C "$KIT_DIR" "$@"; }

add_ignores() {
    local line

    # Without a final newline, the first appended line would join the last one.
    if [[ -s .gitignore && -n "$(tail -c 1 .gitignore)" ]]; then
        echo >>.gitignore
    fi

    for line in "${KIT_IGNORES[@]}" "${GENERATED_IGNORES[@]}"; do
        if ! grep -qxF -- "$line" .gitignore 2>/dev/null; then
            echo "$line" >>.gitignore
        fi
    done
}

remove_ignores() {
    local kept

    [[ -f .gitignore ]] || return 0
    # grep exits 1 when no line is left, which is not an error here.
    kept=$(printf '%s\n' "$@" | grep -vxFf - .gitignore || true)
    printf '%s\n' "$kept" >.gitignore
}

require_free_links() {
    local dir

    for dir in guidelines skills; do
        if [[ -e ".ai/$dir" && ! ".ai/$dir" -ef "$KIT_DIR/$dir" ]]; then
            fail ".ai/$dir already exists and is not from the kit. Move it away, then run this again."
        fi
    done
}

link_kit() {
    local dir

    mkdir -p .ai
    for dir in guidelines skills; do
        ln -sfn "../$KIT_DIR/$dir" ".ai/$dir"
    done
}

clone_kit() {
    local version=${1:-main}

    info "Cloning the kit into $KIT_DIR ($version)"
    git -c advice.detachedHead=false clone --branch "$version" "$REPO_URL" "$KIT_DIR"
}

update_kit() {
    local version=$1

    if [[ -n "$(kit_git status --porcelain --untracked-files=no)" ]]; then
        kit_git status --short --untracked-files=no >&2
        fail "the kit has uncommitted edits. Commit them in $KIT_DIR to keep them through updates, or undo them, then run this again."
    fi

    info 'Fetching the kit'
    kit_git fetch --tags origin

    if [[ -n "$version" ]]; then
        # Commits made on a tag belong to no branch, so switching away would lose them.
        if ! kit_git symbolic-ref --quiet HEAD >/dev/null &&
            [[ -n "$(kit_git rev-list HEAD --not --branches --remotes --tags)" ]]; then
            fail "your commits in $KIT_DIR are on no branch. Keep them with: git -C $KIT_DIR branch my-edits"
        fi

        info "Switching the kit to $version"
        # The trailing -- keeps a version from being read as a path to restore.
        kit_git -c advice.detachedHead=false checkout "$version" --
    fi

    if kit_git rev-parse --verify --quiet '@{upstream}' >/dev/null 2>&1; then
        info 'Applying the latest version'
        if ! kit_git rebase '@{upstream}'; then
            kit_git rebase --abort 2>/dev/null || true
            fail "your commits in $KIT_DIR conflict with the new version; nothing was changed. Resolve it with: git -C $KIT_DIR rebase '@{upstream}'"
        fi
    else
        info "Kit stays on $(kit_git describe --tags --always). To follow the latest version, pass: main"
    fi
}

run_boost() {
    local -a artisan

    if [[ -f .ddev/config.yaml ]] && command -v ddev >/dev/null; then
        artisan=(ddev php artisan)
    elif command -v php >/dev/null; then
        artisan=(php artisan)
    else
        fail 'PHP was not found, so Boost did not run. Run "artisan boost:update" where the app runs.'
    fi

    if [[ ! -f boost.json ]]; then
        info 'Laravel Boost is not set up in this project yet.'
        echo "    Install it (https://laravel.com/php/docs/boost), then run: ${artisan[*]} boost:install"
        return
    fi

    info "Running ${artisan[*]} boost:update"
    "${artisan[@]}" boost:update
}

install_or_update() {
    local version=$1

    require_free_links

    # Without its own .git, git would act on the project's repository.
    if [[ -e "$KIT_DIR/.git" ]]; then
        update_kit "$version"
    elif [[ -e "$KIT_DIR" ]]; then
        fail "$KIT_DIR already exists and is not a clone of the kit. Move it away, then run this again."
    else
        clone_kit "$version"
    fi

    add_ignores
    link_kit
    run_boost
    info 'Done'
}

uninstall() {
    local dir

    [[ -e "$KIT_DIR/.git" ]] || fail "no kit in $KIT_DIR."

    # --all also covers stashes and commits made on a tag.
    if [[ -n "$(kit_git status --porcelain)" || -n "$(kit_git rev-list --all --not --remotes --tags)" ]]; then
        fail "$KIT_DIR holds edits that exist nowhere else. Push or undo them, then run this again."
    fi

    info 'Removing the kit'
    for dir in guidelines skills; do
        if [[ -L ".ai/$dir" ]]; then
            rm ".ai/$dir"
        fi
    done
    rmdir .ai 2>/dev/null || true
    rm -rf "$KIT_DIR"
    remove_ignores "${KIT_IGNORES[@]}"

    if [[ -f boost.json ]]; then
        run_boost
    fi
    info "Done. Still in .gitignore, remove what you want to commit: ${GENERATED_IGNORES[*]}"
}

main() {
    local action=install_or_update

    case "${1:-}" in
        -h | --help)
            usage
            return
            ;;
        --uninstall)
            action=uninstall
            shift
            ;;
        -*)
            usage >&2
            exit 2
            ;;
    esac

    if (($# > 1)) || [[ $action == uninstall && $# -gt 0 ]]; then
        usage >&2
        exit 2
    fi

    [[ -f artisan ]] || fail 'no artisan file here. Run this from the root of a Laravel project.'
    command -v git >/dev/null || fail 'git was not found.'

    "$action" "${1:-}"
}

# Called last, so bash has read the whole script before any of it runs.
main "$@"
