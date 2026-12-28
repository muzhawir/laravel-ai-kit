---
name: wrap-up
description: "Close a finished task before the conversation moves on: read the whole diff, review it against the Filament, Laravel, and testing rules, run Duster, PHPStan, type coverage, and the parallel suite under Pest test impact analysis (Tia), then report without committing. Use when the user runs /wrap-up or accepts a wrap-up offer; /wrap-up pr runs every test without the Tia cache before a pull request to main."
license: MIT
metadata:
    version: "1.0.1"
    author: "https://github.com/muzhawir"
    governed-by: ".ai/guidelines/engineering-principles/guidelines.md"
    depends-on:
        - ".ai/guidelines/pest/core.blade.php"
        - ".ai/guidelines/test-runs/guidelines.blade.php"
        - ".ai/guidelines/test-impact-analysis/guidelines.blade.php"
        - ".ai/guidelines/static-analysis/guidelines.blade.php"
        - ".ai/guidelines/tightenco/duster/core.blade.php"
        - ".ai/guidelines/modern-php/guidelines.md"
        - ".ai/guidelines/sub-agents/guidelines.md"
        - ".ai/guidelines/generated-files/guidelines.blade.php"
        - ".ai/guidelines/wrap-up/guidelines.md"
        - ".ai/skills/dispatch-sub-agents/SKILL.md"
        - ".ai/skills/filament-toolkit/SKILL.md"
        - ".ai/skills/laravel-best-practices/SKILL.md"
        - ".ai/skills/testing-best-practices/SKILL.md"
    updated-at: "2026-12-28"
---

# Wrap-up

Closes a task whose change is complete, before the conversation moves to another feature, module, or problem. It checks the final state of
the working tree against the project's rules and gates, fixes what it finds, and reports. It never commits; the user asks for that
separately.

## Modes

| Invocation | What step 8 runs |
| --- | --- |
| `/wrap-up` | The default run under Tia: it reruns what the changes reach and replays the rest. |
| `/wrap-up pr`, or the user says this wrap-up precedes a pull request to `main` | The pull-request gate (RUN7): every test runs for real, 13–19 minutes. Tia replays can hide a flaky test or a dependency Tia cannot see, and no CI runs the suite, so this is the only full run before the merge. |

## Ground rules

- **In order, nothing skipped.** Fix what a step finds before the next one. A step is never skipped because a mid-task run or an earlier
  wrap-up passed; the only skips are the ones step 1 allows, reported as not run.
- **An edit reopens the gates** (VER8). After any fix made in steps 5–8, go back to step 5.
- **Fix the task, report the rest.** Fix every defect in the task's own change. A defect outside it (another module, an older bug, a
  convention to change) is reported with `file:line`, trigger, and impact (HNT6), unless the change extends or depends on it (WRK3).
- **Never weaken a check** (VER6): no deleted or rewritten test, loosened assertion, ignore comment, or baseline entry without the user's
  approval.
- **Leave others' work alone** (SAF5). Files changed by the user, another session, or another agent are reviewed only to report on them,
  never formatted, reverted, or folded into the task.
- **Gates stay with you** (AGT2). For a non-trivial diff you may dispatch one independent reviewer during steps 3–4 (AGT1), given the
  diff, the task's done criteria, and the rules, never your conclusions; it must finish before step 5, since nothing may change while the
  suite runs (RUN3).

## Steps

### 1. Scope

- Run `git status --short --untracked-files=all` and `git diff --stat HEAD`. Every changed, added, deleted, and untracked file is the
  scope. `.ai/guidelines` and `.ai/skills` link into `.ai-kit/`, a separate repository that the project ignores, so these commands never
  show their changes: run both again with `git -C .ai-kit` and add what they list. If nothing changed in either repository since its last
  commit, say so and stop.
- Separate your own changes of this session from the rest (SAF5); name the rest in the report.
- **App scope:** any file outside `docs/`, `.ai/`, `.claude/`, and the Markdown files at the repository root. With no app scope, steps
  5–8 do not apply: report each as "not run: no app change". With any, all four run.
- Delete, by path, the `--agent` snippet files and `tests/Browser/Screenshots/` captures you created this session; list any others and
  leave them (SAF1, SAF5).

### 2. Load the skills

| The scope holds | Load |
| --- | --- |
| A file under `app/Filament/`, `app/Providers/Filament/`, `resources/views/filament/`, `resources/css/filament/`, or `tests/Feature/Filament/`, or one matching the `paths` of a `/filament-toolkit` rule file | `/filament-toolkit` |
| Any `.php` file, Blade views included | `/laravel-best-practices` |
| Any file under `app/`, `database/`, or `tests/` | `/testing-best-practices` |

Read each loaded skill's instructions and the rule files steps 3–4 select. A review from memory of a rule is not a review.

### 3. Read the whole diff

Read `git diff HEAD`, `git -C .ai-kit diff HEAD`, and every untracked file of both repositories in full, line by line, as if a stranger wrote
it (HNT1). Check at least:

- It does what the task asked, and every artifact it affects changed with it (WRK1): callers, tests, translations, docs, config examples,
  and, for a changed `.ai/guidelines/**` file, its rendered copy in `CLAUDE.md` and `AGENTS.md`, word for word.
- No debris (DSG4): debug output (`dd(`, `dump(`, `ray(`, `var_dump(`), commented-out code, unused imports, stale comments, `TODO`s.
- No secret or personal data in code, fixtures, messages, or logs (SEC4).
- Every new PHP file declares strict types (MPHP1).
- New or changed PHP uses the active runtime's idioms and no deprecated feature (MPHP3, MPHP4, MPHP5).
- A migration has a working `down()` (RES3).
- The attack pass: a malicious or careless user, bad data, two users at once, a retry, a crash halfway, production volume, and the passing
  of time (HNT1, HNT2). Check each failure you cannot rule out with a test, a query, or a run.

### 4. Rule reviews

- **Filament:** each scoped file against every `/filament-toolkit` rule file whose `paths` match it, and every convention whose
  `> Extends:` points at the sections read.
- **Laravel:** the diff against every `/laravel-best-practices` rule file its index maps to the change.
- **Testing:** with `/testing-best-practices`, every changed decision (rule, branch, guard, limit, failure path) has a test (VER9), seen
  failing at its assertion for the rule it names: before the change, or now, by breaking that rule in the smallest way and restoring it
  (VER1). Then check the changed tests against every applicable item of `rules/review.md` and each rule file the change selects. Report
  duplicates and weak tests.
- **Own checks:** a changed skill or script whose instructions name its own checks (e.g. `/filament-toolkit-upgrade`: its unit tests,
  `ruff`, `basedpyright`, `ftk.py validate`) runs them.

### 5. Format

Run `php ./vendor/bin/duster fix --dirty --quiet --silent`. When step 1 found changes that are not yours, list your own `.php` paths
instead of `--dirty` (FMT3). Judge it by its exit code (FMT4): on 1, run `php ./vendor/bin/duster lint` on the same selection, fix the
rest by hand, and rerun `fix` until it exits 0. Read what it changed in `git diff` (FMT5).

### 6. Static analysis

Run `php ./vendor/bin/phpstan analyse --no-progress --no-ansi`, with no level or path arguments (`phpstan.neon` holds them). It must
report 0 errors. `tests/` is outside its paths, so 0 errors says nothing about test code: say so when the scope holds tests.

### 7. Type coverage

Run `php artisan test --type-coverage --compact | grep -v '100%'`. Its `Total:` line must read 99.0 % or more, and it must list no file
the task changed (DSG6); the exit code proves nothing. Otherwise type what it lists in the task's files, then rerun it.

### 8. Suite

Run `php artisan config:clear`, then one of these with the Bash tool's `run_in_background` (RUN2), changing nothing until it ends (RUN3):

- **Default:** `php artisan test --parallel --compact --no-ansi | grep -Ev '^  [.st!⨯]+$'`. Never add a path, a filter, `--no-tia`,
  `--fresh`, or `--ci`.
- **PR mode:** `TIA_OFF=1 php artisan test --parallel --compact --no-ansi | grep -Ev '^  [.st!⨯]+$'`. Never purge for it.
- **After a runtime change Tia does not fingerprint** (database server version, PHP patch release, PHP extension, container image): run the
  purge command in `/testing-best-practices` `rules/test-runs.md` (TIA3), then the default run, which reports `fresh graph`. Purge for nothing else: not after a refactor, and not for a
  stale or unreadable graph, which Tia rebuilds by itself.

Judge the run by its `Tests:` line (RUN5); no `Tests:` line means it crashed. A failure is the task's until shown otherwise (VER7): rerun a
suspected parallel collision's file alone (RUN6), and never call a failure pre-existing without evidence; ask before a checkout or stash
to prove it. Fix, then go back to step 5; Tia reruns the failed tests and the ones the fix touches.

### 9. Report

Lead with what failed, was skipped, or is still open (WRK7). Then:

- One line per step 1–8: its result, or "not run" with the reason.
- The Tia line and the `Tests:` line as printed (affected versus replayed; the PR gate has no Tia line), the PHPStan error count, and the
  type coverage `Total:`.
- What was fixed, with `file:line`; what was found and left (HNT6), worst first; files in the scope that are not yours.

## Closing message

End the report with these lines, in the user's language and in this order:

1. When the scope holds a `.php` file, a reminder to run the Laravel code simplifier, and to rerun the gates if it changes anything (VER8).
   For example:
   `Jangan lupa jalankan /laravel-boost:laravel-code-simplifier pada perubahan ini; kalau ia mengubah kode, jalankan /wrap-up lagi sebelum commit.`
   In PR mode, the rerun is `/wrap-up pr`.
2. When `git status --short` or `git -C .ai-kit status --short` is not empty, a reminder, not a question, naming each repository that has
   changes. For example:
   `Jangan lupa commit dulu sebelum ganti konteks agar riwayat rapi.`
3. Outside PR mode, for example:
   `Kalau ini wrap-up terakhir sebelum PR ke main, jalankan /wrap-up pr agar semua test dijalankan ulang tanpa cache Tia (±13–19 menit).`
4. In PR mode, the step that keeps the next branch incremental (TIA1). For example:
   `Setelah PR di-merge: git switch main && git pull --ff-only, lalu jalankan suite default sekali di main sebelum membuat branch baru.`
5. Always, as the last line: `Siap untuk /compact.`

`/laravel-boost:laravel-code-simplifier` and `/compact` are the user's to run; never claim to have run either.
