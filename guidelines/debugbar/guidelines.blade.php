@if (\Composer\InstalledVersions::isInstalled('barryvdh/laravel-debugbar'))
# Debugbar (DBG)

Laravel Debugbar (`barryvdh/laravel-debugbar`) records every request the browser sends to the local app in `storage/debugbar/`: status,
exceptions with their stack trace, queries with bindings and backtraces, Livewire components, gates, cache, mail, and timing. That record is
evidence of what the request did (EVD1); a hypothesis built from reading code is not. The `/debug-using-debugbar` skill holds how to find
the request (DBG2) and what is not recorded (DBG3). Each rule has an ID for reports to cite and names the principles it rests on.

- **DBG1. Read the recorded request before anything else** (EVD1, EVD5). When the user reports something that happened in the browser
  (e.g. an error page, a red Filament notification, a modal that does not open, an action that does nothing, wrong data on a page, a slow
  page), or asks what a request did (its queries, errors, permissions, timing), load the `/debug-using-debugbar` skill and read the request
  it recorded: before reading code, before forming a hypothesis, without waiting to be asked. Read only what is recorded: never send a
  request that writes data, sends a notification, or starts a job to reproduce a report; when the request is not recorded, ask the user to
  repeat it (SAF1, SAF4).
@endif
