@if (file_exists(base_path('.ddev/config.yaml')))
# Development Environment (DEV)

The app runs in a [DDEV](https://docs.ddev.com) project (`type: laravel`): a web container serving PHP through Laravel Octane on
FrankenPHP, two MariaDB containers (`db` for development, `testdb` for the test suite), and Redis. `.ddev/config.yaml` declares the runtime versions (`php_version`, `nodejs_version`,
`database`) and the running container confirms them (e.g. `ddev php -v`, `ddev describe`); when they differ, the container is what the
app runs on: report the mismatch. Never take a version from memory, the host, or another file (EVD3). Each rule has an ID (e.g. DEV3) for
reports to cite and names the principles it rests on.

## Where Commands Run

- **DEV1. App commands run in the web container** (EVD1, EVD3). The host has no PHP or Composer, and its Node.js, if any, is the wrong
  version: a bare `php`, `artisan`, `composer`, `npm`, or `vendor/bin/*` fails or reaches the wrong runtime, and its output misleads. Run
  each through `ddev`, also when a skill, a guideline, or Boost writes it bare:

  | Need | Command |
  |---|---|
  | Artisan | `ddev artisan <cmd>` |
  | Composer | `ddev composer <cmd>` |
  | npm | `ddev npm <cmd>` |
  | Vendor binary, PHP script | `ddev php <path>` (e.g. `ddev php ./vendor/bin/phpstan analyse`) |
  | Tinker one-liner | `ddev artisan tinker --execute '<php>'` (single-quote the outer string) |
  | Pipe, redirect, env var, several commands | `ddev exec '<cmd>'` (single-quote the whole command so the host shell leaves it alone) |
  | Database client | `ddev mariadb` |

- **DEV2. Repository and file commands run on the host** (EVD3), without `ddev`: e.g. `git`, `gh`, `grep`, `find`, `mlr`. The web
  container has no `gh`, no `mlr`, and no git signing key, and commits here are signed.

## Databases

- **DEV3. The development database holds the user's data** (SAF1, SAF2). Never reset, wipe, reseed, import over, or restore a snapshot
  onto `db` unless the user asks for that action in this conversation: e.g. `migrate:fresh`, `migrate:refresh`, `migrate:rollback`,
  `db:wipe`, `db:seed`, `ddev import-db`, `ddev snapshot restore`, `ddev delete`. `ddev artisan migrate` for a migration the task adds is
  allowed when it drops or rewrites no table, column, or row and its `down()` reverses it (RES3); otherwise ask first. Query `db`
  read-only, showing no personal data (HNT4, SEC4).
- **DEV4. Check the target before a destructive command** (SAF1, SAF4). A command reaches the database its configuration resolves to, not
  the one its flags suggest: `--env=testing` still reaches `db`, because there is no `.env.testing` and only `phpunit.xml` sets
  `DB_HOST=testdb` and `DB_DATABASE=test`.
- **DEV5. The test databases belong to the suite** (SAF5, RUN4). Test runs rebuild `test` and `test_test_<token>` on `testdb`: never
  point a manual command at them while a run may be active. `testdb` (`.ddev/docker-compose.testdb.yaml`) runs the image DDEV builds for
  `db`, so the same MariaDB version and configuration, with its data directory on a tmpfs: its databases live in memory and are gone after
  every `ddev stop` or `ddev restart`, and the next run migrates them again. Nothing on it is user data.

## Containers

- **DEV6. Diagnose before restarting** (EVD5). `ddev describe` shows whether the project runs, its URLs, and its services; `ddev logs`
  shows the web container's log (`-s db` for the database, `-s testdb` for the test database server).
- **DEV7. Restart this project only; ask before stopping others** (SAF1, SAF5). `ddev restart` stops whatever runs in this project's
  containers, so use it only after checking that no test run, worker, or other session uses them (e.g. for "Access denied ... CREATE
  DATABASE" on a parallel test run, which the `post-start` grants on `test%.*` in `.ddev/config.parallel-testing.yaml` fix on restart, or
  for a test database left half-migrated by overlapping runs). `ddev poweroff` and `ddev stop --all` stop every DDEV project on the machine:
  suggest them to the user when a restart does not help; never run them unasked.
- **DEV8. A worktree shares this checkout's containers** (EVD1, SAF5). DDEV mounts only the main checkout: `ddev` run from a git worktree
  executes the main checkout's code against the same containers, databases, test lock, and Tia state. Never send work that runs `ddev`
  into a worktree, a sub-agent's included (AGT4).
@endif
