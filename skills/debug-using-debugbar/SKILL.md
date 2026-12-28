---
name: debug-using-debugbar
description: >
  Inspect what a Laravel request actually did — queries, exceptions, timing, cache, auth, views — by reading
  the profiling data Laravel Debugbar already captured, via Artisan commands. Use when investigating a bug,
  a slow page or endpoint, an N+1 or duplicate query problem, a failing or slow SQL statement, a 500 or
  unexpected status code, or when asked to optimize a request. Use first whenever the user reports something they did or
  saw in the browser: an error page, a failed Filament action or notification, wrong data, or a slow page. Applies even
  when the user does not mention "debugbar" or "profiling".
compatibility: Requires Laravel with fruitcake/laravel-debugbar installed, debug mode enabled, and `debugbar.storage.enabled` set.
license: MIT
metadata:
    version: "1.0.1"
    author: "https://github.com/muzhawir"
    governed-by: ".ai/guidelines/engineering-principles/guidelines.md"
    depends-on:
        - ".ai/guidelines/debugbar/guidelines.blade.php"
        - ".ai/guidelines/test-runs/guidelines.blade.php"
    updated-at: "2026-12-28"
---

> Project fork of the Laravel Boost skill, aligned with the project's Engineering Principles (`.ai/guidelines/engineering-principles/guidelines.md`); where the two differ, the principles win.

## Debugging and optimizing workflow

Commands are written bare (`php artisan`): run them where the project's environment rules say.

1. Find the relevant request (for a Filament action, see "Filament and Livewire requests"):
   ```bash
   php artisan debugbar:find --issues --max=50
   ```
2. Inspect the request summary to see which collectors have data:
   ```bash
   php artisan debugbar:get {id}
   ```
3. Drill into the relevant collector based on the issue type:
   ```bash
   php artisan debugbar:get {id} --collector=exceptions
   ```
4. For query issues, use dedicated query analysis:
   ```bash
   php artisan debugbar:queries {id}
   ```
5. Trace the problem to source code using backtraces and explain its mechanism (EVD5). Before changing code, write a test that
   fails because of the problem — for a query-count problem, one that asserts the count (PRF3) — then fix until it passes and keep
   it (VER2). Run tests as RUN1 in the Test Runs guideline (`.ai/guidelines/test-runs/guidelines.blade.php`) says.

If the storage is empty, there is nothing to debug yet — ask the user to exercise the page or endpoint first, then run
`debugbar:find` again. Trigger it yourself only when the request is read-only. Never trigger a request that writes data, sends
mail or a notification, or starts a job unless the user asks for that request (SAF1, SAF4).

The stored data comes from the development database, which holds real personal data: query bindings, the `auth`, `request`,
and `session` collectors, and `--json` output can all carry it. Show in your output and reports only what the task needs,
masked (SEC4).

## Finding requests

```bash
# List recent requests (shows summary with status, duration, memory, query count)
php artisan debugbar:find

# Filter by URI pattern (fnmatch) and/or HTTP method
php artisan debugbar:find --uri="/api/*" --method=POST

# Only show requests with issues (exceptions, slow queries, duplicates, errors)
php artisan debugbar:find --issues --max=50

# Customize issue thresholds (defaults: --min-queries=50, --min-duration=1000, --min-duplicates=2)
php artisan debugbar:find --issues --min-queries=10 --min-duration=500

# Threshold options also work standalone, filtering on just that criteria
php artisan debugbar:find --min-queries=20
```

`--issues` flags: exceptions, non-2xx status, high query count, slow queries, duplicate query groups, slow request duration, and failed queries. Issue filtering applies on top of the fetched result set — increase `--max` to scan further back.

Queued jobs and Artisan commands are stored with `method` set to `JOB` or `CLI`, only while `debugbar.collect_jobs` is on
(`DEBUGBAR_COLLECT_JOBS=true` in `.env`). Debugbar itself stores a job only on `JobProcessed`, which the worker never fires for a job
that throws; `App\Listeners\RecordFailedJobInDebugbar` stores such an attempt with its exception.

**DBG3. Know what it does not record** (VER8, WRK7). No record exists for a job killed by its timeout, a job run while the setting is off or
before the worker restarted with it, or an error raised before the app boots: read the log (Boost `last-error`, `read-log-entries`) and the
`failed_jobs` table, read-only (HNT4). Say which source the evidence came from.

```bash
php artisan debugbar:find --method=JOB      # queued jobs
php artisan debugbar:find --method=CLI      # artisan commands
```

## Filament and Livewire requests

A Filament page loads with one `GET` (e.g. `/office/employees`); everything after it (an action, a form field update, a table sort or
filter, a modal) is a `POST /livewire-<hash>/update`, so the URI alone never tells which click it was.

**DBG2. Find the request by time and component** (EVD1). List recent requests with `php artisan debugbar:find --max=30` (add `--issues` for
errors and slow pages), then:

- Match the time the user gives, then skip the `Filament\Livewire\DatabaseNotifications` polling, which posts every 30 seconds.
- `debugbar:get <id> --collector=livewire` names each component on the request and its state (`mountedActions` shows the open action);
  `--collector=exceptions` holds the error and its trace when the user saw an error page or a red notification.
- The `livewire` collector's `params` hold the form state, which can carry personal data: show only the keys the task needs, masked
  (SEC4).

## Inspecting a request

```bash
# Summary of all collectors (available collectors depend on config)
php artisan debugbar:get latest
php artisan debugbar:get {id}

# Full data for a specific collector
php artisan debugbar:get {id} --collector=exceptions
```

Pick the collector by issue type:
- **Error/500** → `exceptions` · **Slow page** → `queries`, `time` · **Auth** → `auth`, `gate` · **Cache** → `cache`
- **N+1 / ORM** → `queries`, `models` · **View overhead** → `views` · **External calls** → `http_client`
- **Log output** → `log` (Laravel log events), `messages` (`debug()` calls), `logs` (log file tail)

If the collector name is wrong, the command lists the collectors that actually have data for that request.

## Analyzing queries

```bash
# Overview with duplicate detection, slow flags and failed statements
php artisan debugbar:queries {id}

# Backtrace and params for a specific statement
php artisan debugbar:queries {id} --statement=N

# EXPLAIN plan for a SELECT
php artisan debugbar:queries {id} --statement=N --explain

# Re-execute a SELECT and print its rows: only when the user asks (see below)
php artisan debugbar:queries {id} --statement=N --result
```

`--result` prints the full rows the stored statement returns from the development database, which holds real personal data.
Never use it unless the user asks for it (SEC4). When the task needs values, run your own read-only query that selects only
the columns the task needs, and show them masked. When the user does ask for `--result`, repeat in your output only the
columns the task needs, masked.

The `Flags` column marks `SLOW` and `FAILED` statements; failed statements are listed again below the table with their driver error.

Two separate repetition reports follow the table, and they mean different things:

- **Duplicate queries** — identical SQL *and* identical bindings. Usually a query that should have been cached or hoisted out of a loop.
- **Repeated query shapes with varying bindings** — the same query with a different value each time. This is the classic N+1: an unloaded relation fetched per record. Fix it with eager loading (`with()`). Detection strips literals from the SQL, so `where user_id = 1` and `where user_id = 2` count as one shape.

Use `--statement=N` on any index from those groups to get the backtrace and find the origin.

## JSON output

All three read commands accept `--json`, which is easier to parse than the tables and preserves exact numbers:

```bash
php artisan debugbar:find --issues --json     # array of requests, each with an `issues` list
php artisan debugbar:queries {id} --json      # statements plus `duplicate_groups` and `n_plus_one_groups`
php artisan debugbar:get {id} --json          # raw collector data (`--raw` is the same thing)
```

## Gotchas

- Always start with `debugbar:find --issues` rather than `debugbar:find` — the issue flags surface the most actionable requests immediately.
- The `{id}` is the request ID from the `debugbar:find` output, or use `latest` to inspect the most recent request.
- Collector availability depends on the app's debugbar config — the summary from `debugbar:get` shows which collectors have data.
- The `Dup` column only counts *exact* duplicates (same bindings). For N+1 read the "repeated query shapes" section instead — that is where a per-record lazy load shows up.
- `--explain` and `--result` only work on SELECT queries, and require `--statement=N`. They re-execute against the current database, so results may differ from the original request. `--result` only when the user asks (SEC4, see "Analyzing queries").
- Very large requests are truncated by the debugbar query limits (`debugbar.options.db.soft_limit` / `hard_limit`); an `info` statement in the output says so when it happens.
- `debugbar:clear` removes all stored data, which the user may still need and nothing can restore. Never run it unless the user asks for it (SAF1, SAF5).
