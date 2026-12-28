# Laravel AI Kit

Guidelines and skills for AI coding agents (Claude Code, OpenCode, Zed, and others) working on Laravel and Filament projects.

Read the Indonesian version here: [README_ID.md](README_ID.md).

## Requirements

This kit needs **Laravel Boost**. Read how it works and how to install it here: https://laravel.com/php/docs/boost

## How it works

1. You clone this repository into the `.ai` directory of a Laravel project.
2. Laravel Boost reads `.ai` and generates `CLAUDE.md`, `AGENTS.md`, `.claude/`, and `.agents/`.
3. Your AI agent reads what Boost generated.

Always edit the files in `.ai`. Boost overwrites its own sections of `CLAUDE.md` and `AGENTS.md` on every update.

## Install

Run these commands from the project root.

**1. Add these lines to the project's `.gitignore`**, so the kit and the files generated from it stay out of the project's history:

```gitignore
/.ai
/.agents
/.claude
/AGENTS.md
/CLAUDE.md
```

**2. Clone the kit:**

```bash
git clone https://github.com/muzhawir/laravel-ai-kit.git .ai
```

**3. Let Boost read it.** If Boost is not set up in the project yet, follow the [Boost documentation](https://laravel.com/php/docs/boost). If it is, run:

```bash
php artisan boost:update
```

## Versions

| Tag | Laravel | Filament |
| --- | --- | --- |
| `1.0.0` | 13 | 5 |

The `main` branch always holds the latest version. For a project on an older Laravel or Filament, check out the matching tag after cloning:

```bash
cd .ai
git checkout 1.0.0
cd ..
php artisan boost:update
```

## Update

Get the latest version:

```bash
cd .ai
git pull
cd ..
php artisan boost:update
```

After editing a file in `.ai` yourself, run the same `boost:update` command. `.ai` is a Git repository of its own, so commit your changes from inside it.

## Guidelines

Rules the agent loads in every session. Click a name to read the full document.

| Guideline | What it covers |
| --- | --- |
| [engineering-principles](guidelines/engineering-principles/guidelines.md) | The base of everything else: safety, evidence, correct data, security, performance, design, and verification |
| [laravel](guidelines/laravel/core.blade.php) | How to create files, models, and APIs in Laravel |
| [modern-php](guidelines/modern-php/guidelines.md) | Strict types and the idioms of the PHP version the app runs on |
| [enforce-tests](guidelines/enforce-tests.blade.php) | Every behavior ships with a test |
| [test-design](guidelines/test-design/guidelines.md) | How to design tests that are correct, fast, and organized |
| [test-conventions](guidelines/test-conventions/guidelines.md) | Where tests live and which test tools the project uses |
| [test-runs](guidelines/test-runs/guidelines.md) | Which test command to run, when, and how to read its result |
| [test-impact-analysis](guidelines/test-impact-analysis/guidelines.md) | How Pest reruns only the affected tests (Tia), and its limits |
| [pest](guidelines/pest/core.blade.php) | Writing and running Pest tests, and building test data |
| [pest-plugin-agent](guidelines/pestphp/pest-plugin-agent/core.blade.php) | Quick one-off checks without a test file |
| [static-analysis](guidelines/static-analysis/guidelines.md) | PHPStan and type coverage |
| [duster](guidelines/tightenco/duster/core.blade.php) | Formatting PHP with Duster, only in the files you changed |
| [pint](guidelines/pint/core.blade.php) | Pint runs only through Duster |
| [ddev](guidelines/ddev/guidelines.md) | For projects that run in DDEV: which commands run in the container, and how to keep its databases safe |
| [debugbar](guidelines/debugbar/guidelines.md) | Read the recorded request before guessing at a bug |
| [generated-files](guidelines/generated-files/guidelines.md) | Files that must never be edited by hand |
| [sub-agents](guidelines/sub-agents/guidelines.md) | When and how to split work across sub-agents |
| [wrap-up](guidelines/wrap-up/guidelines.md) | When to offer the `wrap-up` skill |

## Skills

Instructions the agent loads only when the task needs them.

| Skill | When it is used |
| --- | --- |
| [commit](skills/commit/SKILL.md) | Writing commit messages in the Linux kernel style and creating the commits |
| [squash-commit](skills/squash-commit/SKILL.md) | Summarizing a branch into one squash-merge message |
| [wrap-up](skills/wrap-up/SKILL.md) | Reviewing the diff and running every quality gate before closing a task |
| [filament-toolkit](skills/filament-toolkit/SKILL.md) | Writing, reviewing, or refactoring Filament v5 code |
| [filament-toolkit-upgrade](skills/filament-toolkit-upgrade/SKILL.md) | Keeping `filament-toolkit` in sync with new Filament releases (needs Python 3.15 and Node.js) |
| [laravel-best-practices](skills/laravel-best-practices/SKILL.md) | Writing, reviewing, or refactoring Laravel code |
| [testing-best-practices](skills/testing-best-practices/SKILL.md) | Designing and reviewing tests |
| [debug-using-debugbar](skills/debug-using-debugbar/SKILL.md) | Investigating errors and slow pages from requests recorded by Laravel Debugbar |
| [laravel-backup](skills/laravel-backup/SKILL.md) | Configuring backups with `spatie/laravel-backup` |

## Before you use it

Boost installs every file in `guidelines/`; there is no way to pick only some. They assume Pest, Duster, and PHPStan, and some still describe the project they were written for. Review these first, and edit or delete what does not fit:

- `guidelines/ddev`: delete it if the project does not use DDEV
- `guidelines/debugbar`
- `guidelines/generated-files`
- `guidelines/test-conventions`
- `guidelines/test-runs`
- the `Project Conventions` sections in `skills/filament-toolkit/rules`

## License and credits

Released under the [MIT License](LICENSE). These skills are modified versions of skills from other projects, also under the MIT License ([details](THIRD_PARTY_LICENSES.md)):

- `laravel-best-practices` and `testing-best-practices`: [laravel/boost](https://github.com/laravel/boost), Copyright (c) Taylor Otwell
- `debug-using-debugbar`: [barryvdh/laravel-debugbar](https://github.com/barryvdh/laravel-debugbar), Copyright (C) 2013-present Barry vd. Heuvel
- `laravel-backup`: [spatie/laravel-backup](https://github.com/spatie/laravel-backup), Copyright (c) Spatie bvba
