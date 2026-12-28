@if (\Composer\InstalledVersions::isInstalled('bezhansalleh/filament-shield'))
# Generated Files (GEN)

Files a command writes from another source: their generator is their source (WRK4, MPHP1). Each rule has an ID (e.g. GEN1) for reports to
cite and names the principles it rests on.

- **GEN1. Never hand-edit a generated file** (WRK4, SAF1). Filament Shield writes the policies in `app/Policies/` (not
  `app/Policies/Custom/`) with `shield:generate`, and `database/seeders/ShieldSeeder.php` with `shield:seeder`; `ShieldSeeder.php` lacks
  `declare(strict_types=1);` by design (MPHP1). Change the generator's input instead (`config/filament-shield.php`, a custom policy in
  `app/Policies/Custom/`). A hand edit to a generated file is a finding, and so is a fix that needs one.
- **GEN2. Regenerate only when the user asks** (SAF1). `shield:generate` and `shield:seeder` read or write the development
  database: run them only on the user's request for that command.
@endif
