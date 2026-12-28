@if (\Composer\InstalledVersions::isInstalled('phpstan/phpstan'))
# Static Analysis (STA)

The type gates this project runs on `app/`: PHPStan and Pest's type coverage. Each rule has an ID (e.g. STA2) for reports to cite and
names the principles it rests on.

- **STA1. PHPStan runs from its configuration alone** (VER8, DSG6). `phpstan.neon` is the single source of level, paths, and extensions
  (it includes `vendor/pestphp/pest-plugin-phpstan/extension.neon`): run `php ./vendor/bin/phpstan analyse` with no level or path
  argument. `tests/` is not in its `paths` and has many level-10 errors, a known gap: 0 errors says nothing about test code. Add it only as
  its own task (WRK3).
- **STA2. Type coverage stays at 99.0% or more** (DSG6, WRK7). `php artisan test --type-coverage --compact | grep -v '100%'` reports the
  share of typed parameters, returns, and properties in `app/` and runs no tests. The `grep` keeps only the files below 100% and the
  `Total:` line, which must stay at 99.0% or more, with no file the task changed in the list. `artisan test` strips `--min` before Pest
  sees it, so `--min=<percent>` never fails the run.
@endif
