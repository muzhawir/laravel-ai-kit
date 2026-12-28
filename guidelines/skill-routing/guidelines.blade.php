# Skill Routing (SKL)

Skills hold the rules for one kind of work, and they are not in this file: until you load a skill, you do not know its rules. This table says
which skill each kind of work needs. Each rule has an ID (e.g. SKL1) for reports to cite and names the principles it rests on.

- **SKL1. Load the skill before you start** (BND1, EVD1). Before the first step of a task, find every row below that matches it and load
  those skills. Check the table again when the work changes kind, e.g. from fixing code to writing its test.
- **SKL2. Load every match, not just the closest** (BND4). For example, a new Eloquent query with a test needs both
  `/laravel-best-practices` and `/testing-best-practices`.
- **SKL3. Never work from memory of a skill** (EVD1). After the context was compacted, load the skill again. A sub-agent starts without your
  skills: name the ones it needs in its prompt (AGT7).
- **SKL4. The table is not the full list.** When a skill without a row here fits the task by its description, load it too.

| When you are about to | Load first |
| --- | --- |
| Write, review, or refactor Laravel PHP or Blade code | `/laravel-best-practices` |
@if (\Composer\InstalledVersions::isInstalled('filament/filament'))
| Write, review, or refactor Filament v5 code or its tests | `/filament-toolkit` |
| Change a `/filament-toolkit` rule, or update it for a new Filament release | `/filament-toolkit-upgrade` |
@endif
| Write, change, or review a test | `/testing-best-practices` |
| Find out why tests are slow, or why Tia reran or replayed them | `/testing-best-practices` |
@if (\Composer\InstalledVersions::isInstalled('pestphp/pest-plugin-agent'))
| Check that something works, without writing a test file | `/pest-plugin-agent` |
@endif
@if (\Composer\InstalledVersions::isInstalled('barryvdh/laravel-debugbar'))
| Look into anything that went wrong or was slow in the browser, or in a queued job | `/debug-using-debugbar` |
@endif
@if (\Composer\InstalledVersions::isInstalled('spatie/laravel-backup'))
| Set up or change backups | `/laravel-backup` |
@endif
| Start a sub-agent, or check the work of one | `/dispatch-sub-agents` |
| Write a commit message or create a commit | `/commit` |
| Close a finished task, after the user agrees (WRP1) | `/wrap-up` |

Only the user can start `/squash-commit`: suggest it when they squash-merge a branch.
