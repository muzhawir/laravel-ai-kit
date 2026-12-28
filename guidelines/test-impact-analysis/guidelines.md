# Test Impact Analysis (TIA)

Pest's test impact analysis (Tia), turned on for every local run with `pest()->tia()->locally()` in `tests/Pest.php`, records which
source files each test file executes, through a coverage driver (PCOV or Xdebug), and on later runs executes only the tests a change can
reach, replaying the cached results of the rest. Its state lives in the directory `pest()->tia()->directory()` names, or under
`~/.pest/tia/` by default. Know what it reruns, to predict a run's cost and never trust a replay it cannot vouch for (EVD1, VER8).
Commands are written bare (`php artisan test`): run them where, and in the form, the project's environment and test-run rules say. Each
rule has an ID (e.g. TIA3) for reports to cite and names the principles it rests on.

## What It Reruns

- **What a run executes.** New, edited, failed, and affected tests; it replays cached results for the rest, unless the configuration adds
  `filtered()`, which loads only the affected test files and leaves the rest out of the run and of its counts. PHP maps to tests through
  coverage, a migration through the tables each test queried, a Blade view through the tests that rendered it. A comment- or
  whitespace-only edit reruns nothing.
- **Scoped runs stay under Tia.** A run given a path or `--filter` is scoped: within its selection it replays the tests nothing changed
  for and executes the rest without coverage, recording their results but no edges. So a targeted run of an unchanged file only replays
  it; to execute it (to time it or to profile it), switch Tia off for that run the way the project's test-run rules say. A run with Tia
  off writes its results, times included, as each test's latest real run.
- **Where the times are.** The state directory's `graph.json` keeps each test's duration from its last real run, so the full run leaves
  a profile of the whole suite: read it with the `/testing-best-practices` skill's `scripts/tia-profile.php` (the slowest files and tests,
  the estimated parallel wall time, the hub files, and how many test files a change to a given file reruns).
- **It tracks test files, not tests.** Editing one test reruns every test in its file; a changed source file reruns every test file that
  executed any line of it, even a line the test does not depend on.
- **What reruns most or all tests.** A hub file: one nearly every test executes while the application boots, e.g. the service
  providers, `routes/*.php`, the base test case, the models the boot process loads, and any class a framework or
  package runs on every boot (e.g. classes registered from a provider). `tests/Pest.php` and shared test helpers rerun every test that
  executed them. A file in Tia's watch patterns reruns every test: `.env*`, `phpunit.xml*`, `config/**/*.php`, `bootstrap/*.php`, `lang/**`, a non-PHP file
  under `app/`, `tests/**/Fixtures/**`, a migration it cannot parse (deleted ones included). A changed `composer.lock`, `package-lock.json`,
  `phpunit.xml`, or Vite or JS config re-records the whole graph (`fresh graph`); a new PHP minor version drops every cached result. Find
  the hubs of a project with `scripts/tia-profile.php`, never by guessing.
- **What it cannot see.** A runtime change outside its fingerprint (e.g. the database server version, a PHP patch release, a PHP
  extension, the container image) and a file a test reads without executing it, outside the watch patterns: both replay stale results.
  So does code a test setup caches per process instead of executing per test (e.g. routes or configuration compiled once, a seeder
  whose rows are replayed): give each such file a watch pattern (`->watch(['<glob>' => '<test dir>'])`) when the cache is added.
- **How results carry across branches.** Tia keys cached results by git branch and falls back to `main`'s only when `main`'s recorded
  commit is an ancestor of HEAD. When pull requests are squash-merged, a merged branch's commits never become ancestors of `main`: a
  branch with no baseline of its own and none on `main` runs nearly every test for real on its first run. A branch whose recorded commit
  left its history (amend, rebase, reset, squash) re-records the whole graph.

## Keeping Runs Incremental

- **TIA1. Start each branch from a `main` that has a baseline** (SAF5, WRK7). After a pull request merges, and only when `git status` shows
  no uncommitted change, run `git switch main && git pull --ff-only`, then the full Tia run on `main`, before creating the next branch: it
  reruns only what the merge changed, and every branch made from that commit replays `main`'s results. With uncommitted changes, ask
  first. When a branch's first run reports no replayed results, `main` had no baseline: say so, since that run executes nearly every test
  once.
- **TIA2. Keep a branch's history while you work on it** (WRK3). Add a new commit instead of amending, rebasing, or resetting to an earlier
  one. When the user asks for a rewrite, do it and say once that the next run executes every test.
- **TIA3. Purge the state only after a runtime change it cannot see** (the list above; SAF1, VER8): never to clean up, after a refactor,
  or because a run reported a stale or unreadable graph, which Tia rebuilds by itself; a purge also drops `main`'s baseline. Purge only in
  the step the project's wrap-up procedure names; the next full run reports `fresh graph`. The purge deletes, in the state directory,
  exactly the files Pest's `--fresh` would: `graph.json`, `affected.json`, `coverage.*`, `fetch-cooldown.json`, and `worker-*`.
- **TIA4. Put new logic outside hub files** (DSG2, WRK3). An edit to a hub file reruns nearly the whole suite, so new logic goes in the
  narrowest class that needs it, never in a class every boot runs: e.g. a class a package registers at boot delegates its bulky parts
  (schemas, tables, rules) to classes only the code that renders them loads. Before adding to a file that may be a hub, check its reach
  with `scripts/tia-profile.php --reach=<path>`. Moving existing logic out of a hub file is a refactor: propose it, never do it in passing.
- **TIA5. Sub-agents leave the state alone** (SAF5, AGT7). Purging the Tia state, a Tia-off run of the whole suite, and the full Tia run
  belong to the orchestrator.
