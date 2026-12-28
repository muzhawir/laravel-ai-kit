# Test Conventions (TCV)

This project's test layout and test tooling, on top of the Pest guideline (PEST). TCV1 applies when the project uses Filament. Each rule
has an ID (e.g. TCV2) for reports to cite and names the principles it rests on.

- **TCV1. Filament tests follow `/filament-toolkit`** (DSG3). Before writing a Filament test, load the `/filament-toolkit` skill, whose
  `rules/testing.md` sets its structure (five describe blocks, `->call('loadTable')`, `TestAction`, importer tests). Filament code maps to
  test files as follows (PEST3):
    - a resource and its folder contents (pages, relation managers, `Actions/`, `Helpers/`, `Schemas/`, `Tables/`) →
      `tests/Feature/Filament/Resources/{Plural}/{Name}ResourceTest.php`; a nested resource has its own `{Child}ResourceTest.php` in the
      parent's folder. A class in a resource's `Helpers/` that drives no Filament surface by itself (e.g. the `ReferenceHelper` a delete
      guard queries) may instead have its own `Helpers/{Class}Test.php` under the resource's test folder (e.g.
      `tests/Feature/Filament/Resources/Posts/Helpers/ReferenceHelperTest.php`), as `/filament-toolkit` `rules/testing.md` allows;
    - an importer or exporter (`app/Filament/Imports/{Name}Importer.php`, `app/Filament/Exports/{Name}Exporter.php`) →
      `{Name}ImportExportTest.php` beside the resource test;
    - a shared helper or concern in `app/Filament/Helpers/`, `app/Filament/Concerns/`, or `app/Filament/Imports/Helpers/` → its mirrored
      test under `tests/Feature/Filament/`.
- **TCV2. Every date-generating factory is in the clock test** (VER5, COR7). Add each factory that builds a date (PEST5) to
  `tests/Feature/Factories/FactoryClockTest.php`, which checks that no date it builds falls after a frozen today.
- **TCV3. The test tooling stays as configured** (SAF1, DSG5). Installed: `pest-plugin-laravel`, `pest-plugin-livewire`,
  `pest-plugin-phpstan`, `pest-plugin-type-coverage`, `pest-plugin-agent`, and `pest-plugin-browser`; `pest-plugin-arch`, `-mutate`, and
  `-profanity` come with Pest. Changing the tooling is the user's decision:
    - PCOV stays enabled, because Tia needs it; Xdebug stays off.
    - Rector (`pest-plugin-rector`) and Evals are deliberately not installed: never add them or suggest Rector refactors.
    - Sharding (`--update-shards`, `--shard`) is not used: it needs CI.
    - Browser tests are not used: `pest-plugin-browser` is installed, but Playwright is not set up where the tests run, so `visit()`
      cannot run (PRB4). Screenshots land in `tests/Browser/Screenshots/` (gitignored).
