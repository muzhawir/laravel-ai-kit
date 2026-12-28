# Workflow: Release Sync

Use when Filament releases a new v5 version, or when `/filament-toolkit` reports it is stale. Goal: every official section matches the docs of the newest release, and every convention still holds against them.

1. **Versions.** Read `metadata.reference-version` from `$K/SKILL.md` as `OLD`; run `python3 -I "$U/scripts/ftk.py" latest` as `NEW` and `python3 -I "$U/scripts/ftk.py" installed` as `INSTALLED`. When `OLD` equals `NEW`, run `python3 -I "$U/scripts/ftk.py" validate --skill "$K"`, report that the rules are current with its result, and stop: nothing changed, so there is nothing to finish or bump. When `NEW` is newer than `INSTALLED`, tell the user: the rules will describe the docs of `NEW`, so an API added after `INSTALLED` must be confirmed in `vendor/filament` before code relies on it.
2. **Clone both tags without file contents** into the scratch directory (a read of the public repository; no credentials):

    ```bash
    git clone --quiet --filter=blob:none --no-checkout --depth 1 --branch "v$NEW" https://github.com/filamentphp/filament.git "$T/filament"
    git -C "$T/filament" fetch --quiet --depth 1 --filter=blob:none origin tag "v$OLD"
    ```

3. **Locate changes.** Run `python3 -I "$U/scripts/ftk.py" diff --repo "$T/filament" --from "v$OLD" --to "v$NEW" --skill "$K"`. Each row is `STATUS URL TARGET REPO_PATH`; `TARGET` is `rules/<file>.md`, `EXCLUDED`, or `UNMAPPED -> rules/<file>.md`. An `UNMAPPED` row is a page no rule file covers yet; step 4 adds it.
4. **Sync the structure.** Confirm `git -C "$K" status --short .` succeeds and prints nothing, so version control can restore every rule file; when it prints anything, stop and ask the user. Run `python3 -I "$U/scripts/ftk.py" sync-structure --skill "$K" --dry-run`, read every line, then run it without `--dry-run` and read `git -C "$K" diff --stat .`: it must touch only the files the dry run named. When it stops with "fix before syncing", fix that file's structure first and run it again. Then handle each line:
    - `CREATED`: fill the new file's `description` and `paths` (Contract 1) and add it to the Rule Index of `$K/SKILL.md`.
    - `ADDED`: write the section with `markdown/procedures/write-official.md`.
    - `RETITLED`: update every `> Extends:` link pointing at the old anchor (`grep -rn "#<old-anchor>)" "$K/rules"`).
    - `REMOVED`: ask the user where each convention extending that section goes, then delete the section and its frontmatter reference.
    - `ORPHANED`: ask the user where the file's conventions go, then delete the file and its Rule Index row.
    - `NORMALIZED`: the file's frontmatter or spacing was rewritten with every content line kept; check it in `git -C "$K" diff .`.
5. **Rewrite changed sections.** For every diff row whose `TARGET` is `rules/<file>.md`, inspect the change with `git -C "$T/filament" diff "v$OLD" "v$NEW" -- <REPO_PATH>`, then rewrite the affected bullets of that H2 with `markdown/procedures/write-official.md`. The diff only locates changes; write from the fetched page. Ignore `EXCLUDED` rows. Remove every pattern of `config/callout-ignores.txt` that no longer matches any callout (`validate` then reports what it uncovers).
6. **Re-check conventions.** For every H2 changed in steps 4–5, find the conventions extending it (`grep -rn "#<anchor>)" "$K/rules"`) and re-check each against the new official text. When one now contradicts or loosens it, rewrite the convention, never the official rule, and report it. Re-check every convention that says it must be re-checked on each upgrade against `vendor/filament`.
7. **Finish** with `markdown/procedures/finish.md`: set `reference-version` to `NEW`; bump patch when only section text changed, minor when a file, section, or convention was added or removed. Report the diff rows, the sections rewritten, the conventions touched, and the `INSTALLED` versus `NEW` gap.
