# Finish a Change

Input: a `/filament-toolkit` change made by one workflow, and the version bump that workflow names. Output: a formatted, validated skill with updated metadata, and a report. Every workflow ends here.

## 1. Format

Run `npx --yes prettier@3.9.10 --write "$K/**/*.md" "$U/**/*.md"`. Prettier reads the `.prettierrc.json` of each skill directory. The version is pinned so every run formats alike and no unreviewed release runs on the machine; change it only by editing this line and Contract 13 together.

## 2. Validate

1. Run `python3 -I "$U/scripts/ftk.py" validate --skill "$K"` (online). It must end with `0 error(s)`. Fix every error the workflow's change caused. An error the change did not cause is reported with its line, never fixed in passing beyond the workflow's scope.
2. When the run cannot reach the docs, run it again with `--offline` and report every check its warning names as not run.
3. When it warns that there are no host identifiers, ask the user whether to create `.filament-toolkit-forbid` at the host repository root; it is a host file. Only after a yes, run `python3 -I "$U/scripts/ftk.py" init-forbid` and review the draft: keep the project name unless it is a word Filament's docs use, uncomment only the domain-specific model names, and add the domain terms the code does not name (organisation, acronyms, local-language words). Show the list to the user, who decides whether to keep and commit it; then validate again. After a no, report the forbid check as not run.
4. When `ftk.py` or `ftklib/` changed, run `python3 -I -m unittest discover -s "$U/scripts"` as well.

## 3. Update Metadata

In the frontmatter of `$K/SKILL.md`:

- `updated-at`: today (`YYYY-MM-DD`).
- `reference-version`: the release synced to. Release Sync only; every other workflow leaves it.
- `version`: bump as the workflow says. When it leaves the choice open: patch when only section text changed, minor when a rule file, section, or convention was added or removed, major when the Rule File Contract changed.

## 4. Report

In this order:

1. What failed, was skipped, or stays open: checks not run, errors left with their reason, conventions or bullets waiting for the user, defects found in host code (`file:line`, the rule broken).
2. What changed: the items the workflow lists (diff rows, sections written or rewritten, conventions added, changed, or removed, files created or deleted).
3. Every check with its result: Prettier, `validate` (online or offline, with its final line), the unit tests when `ftk.py` or `ftklib/` changed.
4. The new `$K` version and `reference-version`.

Do not commit.
