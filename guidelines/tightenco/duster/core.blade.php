@if (\Composer\InstalledVersions::isInstalled('tightenco/duster'))
# Duster Code Formatter (FMT)

Replaces the `tightenco/duster` package's Boost rules, whose `duster fix --dirty` also rewrites uncommitted files that are not yours
(SAF5). [Duster](https://github.com/tighten/duster) formats and lints PHP by running TLint, PHP_CodeSniffer, PHP CS Fixer, and Pint, in
that order; PHP_CodeSniffer reads `.phpcs.xml.dist` and Pint reads `pint.json`, while TLint and PHP CS Fixer use Duster's defaults.
Commands are written bare (`vendor/bin/duster`): run them where the project's environment rules say. Each rule has an ID (e.g. FMT2) for
reports to cite and names the principles it rests on.

- **FMT1. Duster is the only formatter and linter** (WRK4, DSG3). Format and lint PHP only with `duster fix` and `duster lint`. Never run
  `vendor/bin/pint`, TLint, PHP_CodeSniffer, or PHP CS Fixer on its own, whatever another guideline or skill says: each alone skips the
  other tools' rules.
- **FMT2. Formatting rules change only when the user asks** (SAF1, VER6), and only in `.phpcs.xml.dist` or `pint.json`. Never silence a
  finding with an ignore comment, an exclusion, or a lowered rule.
- **FMT3. Format exactly the files you changed** (WRK3, SAF4, SAF5), after editing PHP and before handing work back:

  ```bash
  vendor/bin/duster fix --quiet --silent app/Foo.php app/Bar.php   # your paths
  vendor/bin/duster fix --dirty --quiet --silent                   # only when every uncommitted .php file is yours
  ```

    - `--dirty` selects every uncommitted `.php` file, untracked ones included, whoever changed it (e.g. the user's unfinished work,
      another session's or a sub-agent's files): check `git status` before using it.
    - `--dirty` and `--diff` replace the path list instead of filtering it: `duster fix --dirty -- app/Foo.php` still rewrites the whole
      dirty tree.
    - Duster's defaults exclude `tests/Pest.php`: `--dirty` skips it, and naming it makes PHP_CodeSniffer exit 1 with "No files were
      checked". Lint it by path and read each tool's verdict instead of the exit code.
    - Never run Duster while a test run is in progress: it rewrites files the run is testing (VER8).
- **FMT4. Judge the run by its exit code** (WRK7). `--quiet --silent` hide the report (a few PHP_CodeSniffer progress lines still print).
  Exit code 0: every selected file is clean. Exit code 1: `fix` rewrote what it could and something is left; run `vendor/bin/duster lint`
  on the same selection to see it, fix it by hand, and rerun `fix` until it exits 0.
- **FMT5. A fix is a code change** (EVD2, VER8). It lands after the tests you ran: read its changes in `git diff`, and rerun the tests when
  it changed more than whitespace or import order.
@endif
