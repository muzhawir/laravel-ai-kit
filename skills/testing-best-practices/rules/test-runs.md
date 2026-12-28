# Test runs in detail

Applies when `tests/Pest.php` reads `TIA_OFF`. The rules themselves (RUN1 to RUN8) are in the Test Runs guideline; this file holds the
project's setup, the reasons, and the timings behind them, under the same IDs. Commands are written bare (`php artisan`): run them where the
project's environment rules say.

## This Project's Tia Setup

The Test Impact Analysis rules (TIA) apply with these facts. `pest()->tia()->directory('storage/framework/tia')->locally()` in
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

## Choosing and reading a run

- **Mid-task runs (RUN1).** After a hub-file change (TIA4) the default command executes nearly the whole suite.
- **Several files (RUN1).** Given several paths, `--parallel` fails with `Too many arguments, expected arguments "path"`. A Pest test's
  class name, which `--filter` matches, is its file's base name. Parallel pays off only for several slow files: each file runs on one
  worker, and every run starts one worker per CPU core.
- **Probes (RUN1).** A probe can call the `tests/Pest.php` helpers, e.g. `actingAsResourceAdmin()`.
- **Timing or profiling a test file (RUN1)** needs it executed, not replayed: run that one file sequentially with Tia off,
  `TIA_OFF=1 php artisan test --compact --no-ansi <file>`, adding `--profile` for its ten slowest tests. Such a run
  writes its results, times included, into Tia's cache as the latest real run; a run under a profiler records inflated times, so
  follow the recipe in `/testing-best-practices` `rules/performance.md`, which restores the cache afterwards.
- **Forbidden options (RUN1).** Collision checks every option of `artisan test --parallel` against ParaTest's option list, which lacks
  `--no-tia`, `--fresh`, and `--ci` ("The "--ci" option does not exist"); a sequential `--fresh` run is also several times slower. The only
  Tia-off run of the whole suite is the pull-request gate (RUN7).
- **How long a full run takes (RUN2).** A default run that reaches every test file (e.g. after a change to `tests/TestCase.php` or a model
  every boot loads) took about 8 minutes on 2026-12-18 (coverage costs about 1.5 times), close to a 10-minute foreground limit, and a run
  killed before it ends records nothing, so the next one starts over. Each file runs on one worker, so the slowest file bounds a run:
  `ImportExportActionGroupHelperTest` took about 320 seconds of one worker in that run.
- **Why nothing may change mid-run (RUN3).** A run snapshots the working tree as tested when it ends: a file edited mid-run is recorded at
  its new content, so the next run skips tests that never saw that content. A commit or lockfile change mid-run discards what the run
  recorded.
- **The run lock (RUN4).** Sequential runs share the `test` database and parallel runs share the `test_test_<token>` databases.
  `AppServiceProvider::serializeTestRuns()` holds the lock: a second run prints "Another test run is in progress; waiting for it to
  finish..." and waits.
- **What the output holds (RUN5).** The `grep` drops the progress lines (one symbol per test, replayed ones included) and keeps failure
  details and the `Tests:` line. A crash is e.g. a fatal error or a failed migration. The Tia line says what ran: `fresh graph` (every test
  executed and recorded), `N affected test files (from M changed files)`, or nothing changed. A filtered default run loads no unaffected
  file, so its `Tests:` line counts only `affected` results and never the whole suite.

## The pull-request gate (RUN7)

No CI runs the suite and replays hide what Tia cannot see, so `/wrap-up pr` executes every test for real once, keeping the graph and
`main`'s baseline. `TIA_OFF=1` makes `tests/Pest.php` skip `->locally()`:

```bash
TIA_OFF=1 php artisan test --parallel --compact --no-ansi | grep -Ev '^  [.st!⨯]+$'
```

Its output has no Tia line and its `Tests:` line counts no replays. Its results become the branch's cache, so the default run after a fix
reruns only the failed and affected tests.

## Databases and migrations (RUN8)

`brianium/paratest` runs one worker per CPU core (`--processes=<n>` overrides). Each worker has its own database `test_test_<token>` on
the test database server (`DB_HOST=testdb`, `DB_DATABASE=test` in `phpunit.xml`); these persist between runs, but not across a
restart of that server, because it keeps its data on a tmpfs. `LazilyRefreshDatabase` (every Feature test, via `tests/Pest.php`) is
parallel-safe: each worker migrates its database once with `migrate:fresh`, which runs every migration (about 0.4 seconds in a sequential
run on 2026-12-18, against about 3.4 seconds when the test databases were on disk), then wraps each test in a transaction.

The project keeps no schema dump (`database/schema/`): with one, `migrate:fresh` would load the dump and skip every migration it marks as
run, so an edited migration would silently leave the old schema in place.
