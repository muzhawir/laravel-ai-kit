@if (\Composer\InstalledVersions::isInstalled('pestphp/pest-plugin-agent'))
# Pest Agent Plugin (PRB)

Replaces the `pestphp/pest-plugin-agent` package's Boost rules, which call `vendor/bin/pest` directly (PEST2) and give install steps for
browser checks whatever the project has set up. A probe runs a one-off Pest snippet without a test file. Each rule has an ID (e.g. PRB2)
for reports to cite and names the principles it rests on.

- **PRB1. Load the skill before any behavioral check** (EVD1). Whenever the user asks you to check, verify, or confirm that something works
  on a route, page, form, model, job, mail, notification, or screenshot, and for any behavioral check after a Blade, Livewire, CSS, or JS
  change, load the `/pest-plugin-agent` skill before anything else.
- **PRB2. Probe through `php artisan test`** (PEST2, SAF5). Run `php artisan test --compact --no-ansi --agent='<php>'`: single quotes
  outside, double quotes for PHP strings inside. When the snippet holds a single quote, write it to a file outside the project (e.g. a
  scratch directory), pass it as `--agent="$(cat <file>)"` (your shell reads the file), and delete the file afterwards (SAF5). The snippet
  gets the Feature bindings (e.g. `TestCase` and the database trait) and the `tests/Pest.php` helpers, but no `beforeEach()`; it runs only
  the snippet, never the suite.
- **PRB3. A probe checks, a test proves** (VER9). A behavior the change adds still needs a permanent test.
- **PRB4. Browser checks run only where the project set them up** (SAF1, DSG5). `visit()` needs `pestphp/pest-plugin-browser` and
  Playwright where tests run. When either is missing, write no browser test or `visit()` snippet, and ask the user before installing or
  setting up anything.
@endif
