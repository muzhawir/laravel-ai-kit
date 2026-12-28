# Test Runs (RUN)

How this project runs its Pest suite: Pest 5 (`pestphp/pest` ^5.0, on PHPUnit 13), in parallel, under test
impact analysis (TIA). These rules make PEST2 concrete here. Commands are written bare (`php artisan`): run them where the project's
environment rules say. Each rule has an ID (e.g. RUN3) for reports to cite and names the principles it rests on.

## This Project's Tia Setup

The Test Impact Analysis guideline (TIA) applies with these facts. `pest()->tia()->directory('storage/framework/tia')->locally()` in
`tests/Pest.php` keeps the state in `storage/framework/tia/` (gitignored), because a container's home directory may be rebuilt on
restart; PCOV is the coverage driver. `TIA_OFF=1` makes `tests/Pest.php` skip `->locally()`, which is
how a run switches Tia off here (`--no-tia` is rejected, RUN1). The default run is `->filtered()`: it loads only the affected test files,
so it neither loads nor replays the rest, and with nothing changed it prints `No affected tests found.` in about 2 seconds. Routes and
configuration are cached per test process (`WithCachedConfig`, `WithCachedRoutes` in `tests/TestCase.php`), so `tests/Pest.php` watches
`routes/**/*.php`, and `database/seeders/ShieldSeeder.php`, whose rows `TestCase::seed()` replays without executing it
(`tests/Support/Authorization/ShieldSeedReplay.php`), and `app/Filament/Resources/**/*Resource.php`, because the admin panel discovers
its components once per test process and restores them from Filament's component cache afterwards
(`tests/Support/Filament/CachedDiscoveryPanel.php`, bound in `TestCase::createApplication()`): a change to any of them reruns every
Feature test. Pull requests are squash-merged (TIA1, TIA2). The TIA3 purge, run only in `/wrap-up` step 8:

```bash
# In bash: an unmatched glob stays literal and rm -f skips it.
rm -f storage/framework/tia/graph.json storage/framework/tia/affected.json storage/framework/tia/coverage.* storage/framework/tia/fetch-cooldown.json storage/framework/tia/worker-*
```

## Commands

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
      test files the change reaches: after a hub-file change (TIA4) it executes nearly the whole suite.
    - **Several files.** The sequential command takes several paths; `--parallel` takes one (`Too many arguments, expected arguments
      "path"`), so select several files by class name with `--filter='ClassA|ClassB'` (a Pest test's class name is its file's base name)
      or pass one directory. Parallel pays off only for several slow files: each file runs on one worker, and every run starts one worker
      per CPU core.
    - **The default run is the full run** that PEST2, the sub-agent rules, and Test Enforcement require; RUN7 is not. The `/wrap-up` skill
      runs it; never ask the user to run the full suite.
    - **A probe** (PRB2) runs as `php artisan test --compact --no-ansi --agent='<php>'`; it can call the `tests/Pest.php` helpers, e.g.
      `actingAsResourceAdmin()`.
    - **Timing or profiling a test file** needs it executed, not replayed: run that one file sequentially with Tia off,
      `TIA_OFF=1 php artisan test --compact --no-ansi <file>`, adding `--profile` for its ten slowest tests. Such a run
      writes its results, times included, into Tia's cache as the latest real run; a run under a profiler records inflated times, so
      follow the recipe in `/testing-best-practices` `rules/performance.md`, which restores the cache afterwards.
    - **Never `--no-tia`, `--fresh`, or `--ci`.** Collision checks every option of `artisan test --parallel` against ParaTest's option
      list, which lacks all three ("The "--ci" option does not exist"); a sequential `--fresh` run is also several times slower. The only
      Tia-off run of the whole suite is the pull-request gate (RUN7).
    - `--retry` does not combine with `--parallel`.
- **RUN2. Run long runs in the background** (VER8). Start the default run, the pull-request gate, and any targeted run holding a slow file
  in the background (Claude Code: the Bash tool's `run_in_background`) and wait for its completion notice; never poll its output. A
  default run that reaches every test file (e.g. after a change to `tests/TestCase.php` or a model every boot loads) took about 8
  minutes on 2026-12-18 (coverage costs about 1.5 times), close to a 10-minute foreground limit, and a run killed before it ends records
  nothing, so the next one starts over. Each file runs on one worker, so the slowest file bounds a run:
  `ImportExportActionGroupHelperTest` took about 320 seconds of one worker in that run.
- **RUN3. Nothing changes while a run is in progress** (VER1, VER8). No edit by you, a sub-agent, or Duster; no commit, checkout, or
  rebase; no Composer or npm change. A run snapshots the working tree as tested when it ends: a file edited mid-run is recorded at its new
  content, so the next run skips tests that never saw that content. A commit or lockfile change mid-run discards what the run recorded.
- **RUN4. One run at a time** (SAF5). Across all sessions and sub-agents, sequential runs share the `test` database and parallel runs share
  the `test_test_<token>` databases, so overlapping runs corrupt each other. `artisan test` holds a lock for the whole run
  (`AppServiceProvider::serializeTestRuns()`): a second run prints "Another test run is in progress; waiting for it to finish..." and
  waits. `vendor/bin/pest`, `phpunit`, and `paratest` skip the lock: never run them.
- **RUN5. Read the result, not the exit code** (WRK7). The `grep` drops the progress lines (one symbol per test, replayed ones included)
  and keeps failure details and the `Tests:` line. The pipe hides the exit code, so judge the run by its `Tests:` line:
    - **No `Tests:` line means the run crashed** (e.g. a fatal error, a failed migration): read the output above it; never report the run
      as passing. The one exception is a default run that found nothing to run: it prints `No affected tests found.` instead, which
      verifies nothing new (VER8).
    - The Tia line says what ran: `fresh graph` (every test executed and recorded), `N affected test files (from M changed files)`, or
      nothing changed. The `Tests:` line counts `affected` (executed) and `replayed` results; a filtered default run loads no unaffected
      file, so it counts only `affected` ones and never the whole suite. A replayed result is the last real run's
      outcome, not a new run: report which counts you saw (VER8).
    - `--no-progress` is no substitute for the `grep`: in parallel it also drops the passed count.
- **RUN6. A failure is yours until proven otherwise** (VER7). A failing test that touches job batches or the filesystem (e.g.
  `*ImportExportTest.php`) may be a parallel-worker collision: rerun its file alone. If it passes alone, it is not fixed: it breaks a
  parallel-safety rule (PEST4), so fix or report it.
- **RUN7. The pull-request gate runs every test with Tia off** (VER8). No CI runs the suite and replays hide what Tia cannot see, so
  `/wrap-up pr` executes every test for real once before a pull request to `main`, keeping the graph and `main`'s baseline. `TIA_OFF=1`
  makes `tests/Pest.php` skip `->locally()`; run it only in `/wrap-up pr` step 8:

  ```bash
  TIA_OFF=1 php artisan test --parallel --compact --no-ansi | grep -Ev '^  [.st!⨯]+$'
  ```

  Its output has no Tia line and its `Tests:` line counts no replays. Its results become the branch's cache, so the default run after a fix
  reruns only the failed and affected tests.

## Databases and Migrations

`brianium/paratest` runs one worker per CPU core (`--processes=<n>` overrides). Each worker has its own database `test_test_<token>` on
the test database server (`DB_HOST=testdb`, `DB_DATABASE=test` in `phpunit.xml`); these persist between runs, but not across a
restart of that server, because it keeps its data on a tmpfs. `LazilyRefreshDatabase` (every Feature test, via `tests/Pest.php`) is
parallel-safe: each worker migrates its database once with `migrate:fresh`, which runs every migration (about 0.4 seconds in a sequential
run on 2026-12-18, against about 3.4 seconds when the test databases were on disk), then wraps each test in a transaction.

- **RUN8. A migration change is tested through the default run; never `schema:dump`** (VER8, COR5). After changing a migration, run the
  default command; no `--recreate-databases` is needed. The project keeps no schema dump (`database/schema/`): with one, `migrate:fresh`
  would load the dump and skip every migration it marks as run, so an edited migration would silently leave the old schema in place.
