@if (is_file(base_path('tests/Pest.php')) && str_contains(file_get_contents(base_path('tests/Pest.php')), 'TIA_OFF'))
# Test Runs (RUN)

How this project runs its Pest suite: Pest 5 (`pestphp/pest` ^5.0, on PHPUnit 13), in parallel, under test
impact analysis (TIA). These rules make PEST2 concrete here. Commands are written bare (`php artisan`): run them where the project's
environment rules say. The reasons, the timings, and the project's Tia and database setup are in the `/testing-best-practices` skill's
`rules/test-runs.md`: read it before you time or profile a test, change the test setup, or explain a result these rules do not cover. Each
rule has an ID (e.g. RUN3) for reports to cite and names the principles it rests on.

- **RUN1. A targeted run while you work, the default run to finish** (VER8). Where a skill or package guideline gives
  `vendor/bin/pest <args>`, `php artisan test <args>`, `--dirty`, or "the narrowest set of tests", use these commands (RUN4):

  ```bash
  # Targeted: the test files that cover your change. A scoped run: Tia replays the selected tests nothing changed for and
  # executes the rest, recording their results but not their coverage edges.
  php artisan test --compact --no-ansi tests/Feature/Models/PostTest.php tests/Feature/Models/CommentTest.php
  php artisan test --parallel --compact --no-ansi --filter='PostTest|CommentTest' | grep -Ev '^  [.st!⨯]+$'

  # Default: Tia runs only the test files the changes since its last run can reach (filtered: the rest are not loaded). Parallel.
  php artisan test --parallel --compact --no-ansi | grep -Ev '^  [.st!⨯]+$'
  ```

    - **Mid-task, run the targeted command** on the test files that mirror what you changed (PEST3, TCV1) and on the tests of every caller
      you found (WRK2); add `--filter='<test name>'` to iterate on one test. Run the default command mid-task only when you cannot name the
      test files the change reaches.
    - **Several files.** The sequential command takes several paths; `--parallel` takes one, so select several files by class name with
      `--filter='ClassA|ClassB'` or pass one directory.
    - **The default run is the full run** that PEST2, the sub-agent rules, and Test Enforcement require; RUN7 is not. The `/wrap-up` skill
      runs it; never ask the user to run the full suite.
    - **A probe** (PRB2) runs as `php artisan test --compact --no-ansi --agent='<php>'`.
    - **Never `--no-tia`, `--fresh`, or `--ci`**, and never `--retry` with `--parallel`.
- **RUN2. Run long runs in the background** (VER8). Start the default run, the pull-request gate, and any targeted run holding a slow file
  in the background (Claude Code: the Bash tool's `run_in_background`) and wait for its completion notice; never poll its output.
- **RUN3. Nothing changes while a run is in progress** (VER1, VER8). No edit by you, a sub-agent, or Duster; no commit, checkout, or
  rebase; no Composer or npm change.
- **RUN4. One run at a time** (SAF5), across all sessions and sub-agents: overlapping runs corrupt each other's databases. `artisan test`
  holds a lock for the whole run; `vendor/bin/pest`, `phpunit`, and `paratest` skip it: never run them.
- **RUN5. Read the result, not the exit code** (WRK7). The pipe hides the exit code, so judge the run by its `Tests:` line:
    - **No `Tests:` line means the run crashed**: read the output above it; never report the run as passing. The one exception is a default
      run that prints `No affected tests found.`, which verifies nothing new (VER8).
    - The `Tests:` line counts `affected` (executed) and `replayed` results. A replayed result is the last real run's outcome, not a new
      run: report which counts you saw (VER8).
    - Never replace the `grep` with `--no-progress`: in parallel it also drops the passed count.
- **RUN6. A failure is yours until proven otherwise** (VER7). A failing test that touches job batches or the filesystem (e.g.
  `*ImportExportTest.php`) may be a parallel-worker collision: rerun its file alone. If it passes alone, it is not fixed: it breaks a
  parallel-safety rule (PEST4), so fix or report it.
- **RUN7. The pull-request gate runs every test with Tia off** (VER8). `/wrap-up pr` runs it once, in step 8, before a pull request to
  `main`. Never start it at any other time.
- **RUN8. A migration change is tested through the default run; never `schema:dump`** (VER8, COR5). No `--recreate-databases` is needed.
@endif
