# Debugbar (DBG)

Laravel Debugbar (`barryvdh/laravel-debugbar`) records every request the browser sends to the local app in `storage/debugbar/`: status,
exceptions with their stack trace, queries with bindings and backtraces, Livewire components, gates, cache, mail, and timing. That record is
evidence of what the request did (EVD1); a hypothesis built from reading code is not. Each rule has an ID (e.g. DBG2) for reports to cite
and names the principles it rests on.

- **DBG1. Read the recorded request before anything else** (EVD1, EVD5). When the user reports something that happened in the browser
  (e.g. an error page, a red Filament notification, a modal that does not open, an action that does nothing, wrong data on a page, a slow
  page), or asks what a request did (its queries, errors, permissions, timing), load the `/debug-using-debugbar` skill and read the request
  it recorded: before reading code, before forming a hypothesis, without waiting to be asked. Read only what is recorded: never send a
  request that writes data, sends a notification, or starts a job to reproduce a report; when the request is not recorded, ask the user to
  repeat it (SAF1, SAF4).
- **DBG2. Find the request by time and component** (EVD1). Run `php artisan debugbar:find --max=30` (add `--issues` for errors and slow
  pages) and match the time the user gives. Every Filament action, form update, and table interaction is a `POST /livewire-<hash>/update`;
  skip the updates `Filament\Livewire\DatabaseNotifications` polling sends every 30 seconds. Identify the right update with
  `debugbar:get <id> --collector=livewire` (component class and mounted action) and `--collector=exceptions`.
- **DBG3. Know what it does not record** (VER8, WRK7). With `DEBUGBAR_COLLECT_JOBS=true` in `.env`, each run of a queued job (e.g. a recap
  export, an archive build, an import) is recorded as method `JOB` (`debugbar:find --method=JOB`); Debugbar itself stores a job only on
  `JobProcessed`, so `App\Listeners\RecordFailedJobInDebugbar` records an attempt that throws, with its exception. No record exists for a
  job killed by its timeout, a job run while the setting is off or before the worker restarted with it, or an error raised before the app
  boots: read the log with Boost `last-error` or `read-log-entries`, and the `failed_jobs` table read-only (HNT4). Say which source the
  evidence came from.
