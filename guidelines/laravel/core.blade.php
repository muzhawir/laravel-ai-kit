# Laravel (LRV)

Replaces Boost's Laravel core rules, whose seeder for every new model breaks DSG1; their testing rules are in the Pest guideline (PEST).
Commands are written bare (`php artisan`): run them where the project's environment rules say. Each rule has an ID (e.g.
LRV2) for reports to cite and names the principles it rests on.

- **LRV1. Generate files with Artisan, then make them strict** (DSG3, MPHP1). Create a new file (e.g. a migration, controller, model) with
  `php artisan make:<type>`, and a generic PHP class with `php artisan make:class`; then add `declare(strict_types=1);`. List the
  generators with `php artisan list` and confirm their options with `php artisan <command> --help` (EVD3).
- **LRV2. Artisan runs without prompts** (COR5). Pass `--no-interaction` to every Artisan command, plus the options the change needs: a
  prompt that waits for input stalls the command or answers with a default nobody chose.
- **LRV3. A model comes with only what the task uses** (DSG1). Create a factory when a test or seeder builds the model, and a seeder only
  when the user asks for seeded data; check `php artisan make:model --help` for the options.
- **LRV4. An API returns resources, never whole models** (SEC5, DSG3). An API endpoint returns Eloquent API Resources that list the
  fields the actor may see, under a version prefix, unless existing API routes settle another convention; like anything new, it is
  private until an explicit rule opens it (SEC7).
- **LRV5. Link through the framework's URL helpers** (DSG3). Link to another page with `route()` and its named route, or with the URL
  method the target's package provides, never a hand-built path.
