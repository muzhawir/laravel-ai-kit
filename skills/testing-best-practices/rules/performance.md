# Test suite performance

These settings apply to the project, not to individual tests. Read `rules/isolation.md` for choices within a test.

In this project, tests run only as RUN1 in the Test Runs guideline (`.ai/guidelines/test-runs/guidelines.blade.php`) says, and no CI runs the suite. Never run `vendor/bin/pest`, and never add an option RUN1 does not list. A setting below that the project lacks is a proposal for the user, not a change to make in passing (WRK3).

Fetch `https://pestphp.com/docs/optimizing-tests` for Pest options that make test runs faster.
Verify each flag in the documentation of the installed version before proposing it (EVD3).

Measure before changing a setting. Find the slow test first, and apply a project-wide setting only after identifying the costly work.

## Test environment

- Set `BCRYPT_ROUNDS=4` in `phpunit.xml`. Do not create `.env.testing`: the project has none, and only `phpunit.xml` configures the test environment. The default value is 12, and the hash then takes most of the time of each test that signs a user in.
- Disable Xdebug. Keep PCOV enabled: Test Impact Analysis needs it as its coverage driver.
- Disable packages that perform work on every request in the test environment. Examples are Pulse, Telescope, and Nightwatch.
- The `WithCachedConfig` and `WithCachedRoutes` traits build the configuration and the routes once per test process. Adopt them only where a measurement shows they pay: on 2026-12-17 they cut a two-file sequential benchmark here by about 8%. With them, coverage no longer ties every test to the route files, so a Tia watch pattern on `routes/**` must take over (`tests/TestCase.php` and `tests/Pest.php` show whether this project uses them).
- Call `withoutVite()`, or `withoutMix()`, so the framework does not resolve a built asset.
- A seeder many tests run, that writes the same rows into the same starting state every time (e.g. a generated roles-and-permissions seeder), may run once per test process and have its rows replayed afterward, with the seeder's own semantics, only after a test proves the replay leaves exactly the rows the real seeder leaves, both into empty tables and over rows a test set up first (TDS5). The replay no longer executes the seeder, so add a Tia watch pattern for it. `tests/Support/Authorization/ShieldSeedReplay.php` shows how this project does it.
- Never give a helper method of a test class a name that starts with `test`: Duster's PHP CS Fixer rules take it for a test, rename it to snake case, and add `@test`, which breaks every caller.

## Global fakes

Put these three calls in the base `Pest.php` of the project:

- `Http::preventStrayRequests()`, because one request that reaches the network can slow the suite. It catches requests that go through Laravel's HTTP client. Check direct Guzzle and cURL usage separately.
- `Sleep::fake(syncWithCarbon: true)`, so a retry and a backoff do not sleep.
- `Exceptions::fake()`, so the suite does not report an exception to an external service.

## How to run the suite in parallel

The default run of RUN1 is already parallel: it spreads tests across the machine's CPU cores, one worker per core. Run it exactly as RUN1 writes it, in the background (RUN2), one run at a time (RUN4).

A parallel run gives each process a separate database. Each test must meet the conditions below. A test that fails only in parallel breaks one of them.

- The test creates each record that it reads. It does not read a record that another test creates.
- The test does not depend on the order of the run.
- The test does not share a file, a cache key, or a queue with another test. Give each process a separate name for such a resource.

## How to run fewer tests

Test Impact Analysis is already on for every local run (`pest()->tia()->locally()->filtered()` in `tests/Pest.php`), so the default run of RUN1 loads and executes only the test files that the recent changes affect; the others are left out of the run. Never pass `--tia`, `--no-tia`, or `--fresh`. A path or `--filter` makes the run a scoped targeted run (RUN1): Tia stays on, replays the selected tests nothing changed for, and executes the rest without recording coverage edges. To execute a test Tia would replay, for timing or profiling, use the commands in "How to find a slow test". A replayed result is not a fresh run: report the affected and replayed counts as the run printed them (RUN5, VER8).

Without `filtered()`, Pest replays cached results rather than skipping unaffected tests. The cache includes each produced value and the covered lines and branches. Pest finds affected Laravel, Symfony, Livewire, and Inertia tests without configuration.

## How to split tests across CI

Not used in this project: sharding needs CI, and no CI runs the suite. Do not run `--update-shards` or `--shard`, and do not create or commit `tests/.pest/shards.json`.

## How to find a slow test

Work from the whole suite down to one function. Each step narrows where the time goes; stop as soon as the cause is clear. Design the fix by `rules/test-design.md` (TDS6 to TDS8), and never make a test faster by asserting less (TDS13).

1. **The suite.** After a default run, Tia's cache holds every test's duration from its last real run. Read it:

   ```bash
   php .ai/skills/testing-best-practices/scripts/tia-profile.php --top=25
   php .ai/skills/testing-best-practices/scripts/tia-profile.php --top=5 --reach=app/Path/To/File.php
   ```

   It prints the CPU total, the median and p90 test, the estimated wall time on 16 workers and the file that bounds it (one file runs on one worker), the slowest files and tests, the hub files nearly every test file executes, and, per `--reach`, how many test files a change to that file reruns and what they cost. The times come from whichever run last executed each test: a parallel run records slower times than a sequential one, so compare runs of the same kind. Judge a file by its total (it bounds the parallel run) and by its average per test (it shows a costly pattern).

2. **One file, measured alone.** Time the suspect file sequentially with Tia off, so nothing is replayed, and list its slowest tests:

   ```bash
   TIA_OFF=1 php artisan test --compact --no-ansi --profile tests/Feature/Path/To/SuspectTest.php
   ```

   The run writes its results into Tia's cache as the latest real run. Compare tests of the same file: a test far slower than its neighbours repeats expensive work (a render, a request, a rebuild, a full-table check) that a cheaper layer could prove (TDS6, TDS7).

3. **One test, by function: xhprof.** This step needs the `xhprof` extension installed for the PHP build but not loaded. Run every command of this step where PHP runs (in a container setup, inside the container: its `/tmp` is not the host's). Load the extension for one run only, through `PHP_INI_SCAN_DIR`, which also reaches the Pest process that `artisan test` starts; the prepend script profiles each process and writes `/tmp/xhprof-run/<pid>-pest.json`. Back up Tia's cache first and restore it after, because the profiled run records inflated times:

   ```bash
   mkdir -p /tmp/tia-backup && cp -p storage/framework/tia/*.json /tmp/tia-backup/
   rm -rf /tmp/xhprof-run && mkdir -p /tmp/xhprof-run/ini && printf "extension=xhprof-zts-85\nauto_prepend_file=$PWD/.ai/skills/testing-best-practices/scripts/xhprof-prepend.php\n" > /tmp/xhprof-run/ini/xhprof.ini && XHPROF_OUT=/tmp/xhprof-run PHP_INI_SCAN_DIR=:/tmp/xhprof-run/ini TIA_OFF=1 php artisan test --compact --no-ansi --filter="<test name>" tests/Feature/Path/To/SuspectTest.php
   cp -p /tmp/tia-backup/*.json storage/framework/tia/ && rm -rf /tmp/tia-backup
   ls /tmp/xhprof-run
   php .ai/skills/testing-best-practices/scripts/xhprof-top.php /tmp/xhprof-run/<pid>-pest.json --top=30
   php .ai/skills/testing-best-practices/scripts/xhprof-top.php /tmp/xhprof-run/<pid>-pest.json --sort=incl --match='App\'
   rm -rf /tmp/xhprof-run
   ```

   - The extension file is named after the PHP build: `php -i | grep '^extension_dir'` shows the directory that holds it (e.g. `xhprof-zts-85.so` for a thread-safe PHP 8.5). Never enable it permanently (e.g. in an `.ini` PHP always loads): that changes the environment, and the extension slows every request.
   - The profile covers the whole process: Pest's start-up and the worker's first migration are in it. Read the project's own code with `--match='App\'` and `--sort=incl` to find the call that costs the most, and the default exclusive sort to find where the time is finally spent.
   - Wall time far above CPU time in a row (e.g. `PDOStatement::execute`) is time spent waiting on the database: count the queries in step 4. CPU time close to wall time is PHP work: rendering, hydration, loops.
   - xhprof slows the code it measures; compare functions within one profile, never a profiled time with an unprofiled one.

4. **Queries (only when step 3 shows database wait).** Measured on 2026-12-17, the suite is bound by PHP CPU (the web container near 800% CPU, MariaDB about 50%), so start with steps 1 to 3. When one test does wait on the database, count and time its queries: add a temporary `DB::listen(fn ($query) => fwrite(STDERR, $query->time . ' ms ' . $query->sql . PHP_EOL));` at the start of the test, run it as in step 2 with `--filter`, then remove the listener (DSG4). A query count that grows with the rows the test creates is an N+1 in the code under test (PRF2): report or fix it there, not in the test.

## Common errors

- The run loads Xdebug for a test that does not need it.
- `BCRYPT_ROUNDS` keeps the default value, because `phpunit.xml` does not set it.
- The code under test calls the real `sleep()`, and `Sleep::fake()` then does not help.
