@if (\Composer\InstalledVersions::isInstalled('pestphp/pest'))
# Pest (PEST)

Replaces Boost's Pest core rules, which call `vendor/bin/pest` directly. Look up the Pest API of the installed major version in Boost
`search-docs` or the [Pest docs](https://pestphp.com/docs); examples for another major may not apply (EVD3). Commands are written bare
(`php artisan test`): run them where, and in the form, the project's environment and test-run rules say. Each rule has an ID (e.g. PEST3)
for reports to cite and names the principles it rests on.

- **PEST1. Load the testing skill first** (VER1, DSG3). Load `/testing-best-practices` before designing, writing, or reviewing a test,
  and `/pest-plugin-agent` before a probe (PRB1). Where this guideline or a project test guideline addresses the same point as these
  two skills, the guideline wins.
- **PEST2. Run tests through `php artisan test`: narrow while working, the full run to finish** (VER8). Mid-task, run the test files that
  cover the change and the tests of every caller you found (WRK2), e.g. `php artisan test --compact <files>`, with
  `--filter='<test name>'` to iterate on one test. The task is done only when the project's full run passes on the final code. Never call
  `vendor/bin/pest`, `phpunit`, or `paratest` directly: `artisan test` is the entry point the project can guard (e.g. with a run lock).
- **PEST3. A test file mirrors the code it covers** (DSG3). A class's test mirrors its `app/` path under `tests/Feature/`, suffixed
  `Test`: `app/Models/Post.php` → `tests/Feature/Models/PostTest.php`. `tests/Unit/` holds only tests of framework-free code. Create the
  file with `php artisan make:test --pest <Path/To/Name>Test --no-interaction` (add `--unit` for `tests/Unit/`), with no suite directory
  in the name (`Models/PostTest`, not `Feature/Models/PostTest`), then add `declare(strict_types=1);` (MPHP1).
- **PEST4. A test passes regardless of what else runs, in any order, against a database empty except for its own setup** (VER5):
    - Never assert a fixed row or primary-key count, depend on globally seeded rows, or assume the test runs first or alone; assert on
      the rows the test created.
    - For a unique key shared across rows (e.g. unique on `user_id` + `year`), pass explicit distinct values instead of letting factories
      randomize: a rare collision recurs quickly across parallel reruns.
    - Never key real Redis or filesystem state on a constant; isolate it per process with `ParallelTesting::token()`.
- **PEST5. Factories build every row and date they need** (VER5, COR7):
    - Build a model with its factory and the states it already has before setting attributes by hand, and call Faker the way the
      surrounding code does (`$this->faker` or `fake()`) (DSG3).
    - Give a required foreign key a related factory (`'post_id' => Post::factory()`), never an existing row
      (`Post::query()->inRandomOrder()->value('id')`): the test table is empty, so the key is `null`. Seeders that reuse existing rows
      pass `->recycle(Post::all())`.
    - Create only the rows a test reads or asserts; a `beforeEach()` fixture most tests do not use is setup cost on every test.
    - Build every factory date from Carbon (`now()->subYears(2)`, `fake()->dateTimeBetween($start, now())`, `fake()->date(max: now())`,
      `fake()->year(now())`), never from Faker's relative strings (`'now'`, `'-2 years'`) or `date('Y')`: those read the real clock, so
      under `travelTo()` a date can land after the frozen today and flip outcomes at random.
- **PEST6. A test is part of the application** (SAF1, VER6). Never delete a test or test file without the user's approval; change or skip
  one only as VER6 allows.
@endif
