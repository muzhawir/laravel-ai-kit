# Modern PHP (MPHP)

Write PHP for the version the app runs on, in that version's newest idioms, not in the older habits training data favors. Each rule has an
ID (e.g. MPHP3) for reports to cite and names the principles it rests on.

- **MPHP1. Every PHP file declares strict types** (COR5, DSG6). `declare(strict_types=1);` is the first statement after `<?php`, before
  any `namespace` or `use`, in every file you create (including `artisan make:*` output, whose stubs omit it) and in every existing file
  that lacks it. Exempt: templates (e.g. `*.blade.php`) and files a generator rewrites, whose generator is their source (WRK4), e.g. a
  seeder a package command regenerates.
- **MPHP2. Fix what strict types break** (EVD2, VER8). Calls made from a file stop coercing scalars once it declares strict types (e.g.
  `'5'` or `null` passed to an `int` parameter throws a `TypeError`): when you add it, find each such call, fix it at its source (never
  with a cast that hides a wrong value, COR5), and run the tests that execute the file.
- **MPHP3. Target the active runtime; never assume its version** (EVD3, BND4). Before writing PHP, read the version the app runs on with
  `php -v` where the app runs (e.g. its container or server), never the host's PHP or your memory. Every feature of that version is
  available. When `composer.json` `require.php` allows an older version, say so once: static analysis and production follow it, and
  raising it is the user's decision (EVD6).
- **MPHP4. Write that version's idioms** (DSG1, DSG6). Training data favors older PHP. Before writing, check what the active version and
  the versions before it added (e.g. operators, syntax, functions, attributes, types), and in code you write or change take the newest
  form that fits over the older idiom it replaces. Confirm each feature in that version's release notes or the PHP manual's migration
  guide, or with a lint run, never from memory (EVD3).
    - Framework first where the surrounding code uses it (DSG3): e.g. Laravel's Collections, `Str`, `Arr`, and Carbon beat native
      functions there; the native forms are for plain arrays and strings.
    - Existing code is not rewritten to new syntax in passing (WRK3): propose it.
- **MPHP5. No deprecated features** (COR5, RES3). Use nothing the active version deprecates or removes (e.g. functions, syntax, casts,
  signatures, settings); its migration guide lists them. When unsure, run the new code once with every error reported
  (`error_reporting=-1`). A deprecation notice in any run is a defect: fix it at its source, never suppress it (VER6). In code you change,
  replace each deprecated use; report the rest (WRK3, HNT6).
- **MPHP6. The gates decide what syntax ships** (VER8, WRK4). Valid PHP the gates cannot parse does not ship: the project's formatter,
  linter, and static analysis must pass on it. A tool may emit broken code for new syntax (e.g. a property hook declared after a
  constructor once broke PHP CS Fixer and Pint): write the form the gates accept and report the tool's gap; never exclude the file or
  silence the rule (VER6).
