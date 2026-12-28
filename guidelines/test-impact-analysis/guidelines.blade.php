@if (is_file(base_path('tests/Pest.php')) && str_contains(file_get_contents(base_path('tests/Pest.php')), '->tia()'))
# Test Impact Analysis (TIA)

Pest's test impact analysis (Tia), turned on for every local run with `pest()->tia()->locally()` in `tests/Pest.php`, records which
source files each test file executes, through a coverage driver (PCOV or Xdebug), and on later runs executes only the tests a change can
reach, replaying the cached results of the rest. Its state lives in the directory `pest()->tia()->directory()` names, or under
`~/.pest/tia/` by default. What it reruns, what it cannot see, TIA1 (starting a branch), and TIA4 (hub files) are in the
`/testing-best-practices` skill's `rules/test-impact-analysis.md`: read it before you explain a rerun or a replay, start a branch, or add
code to a file most tests load. Each rule has an ID (e.g. TIA3) for reports to cite and names the principles it rests on.

- **TIA2. Keep a branch's history while you work on it** (WRK3). Add a new commit instead of amending, rebasing, or resetting to an earlier
  one. When the user asks for a rewrite, do it and say once that the next run executes every test.
- **TIA3. Purge the state only after a runtime change it cannot see** (SAF1, VER8; "What it cannot see" in the rule file lists
  them): never to clean up, after a refactor,
  or because a run reported a stale or unreadable graph, which Tia rebuilds by itself; a purge also drops `main`'s baseline. Purge only in
  the step the project's wrap-up procedure names; the next full run reports `fresh graph`. The purge deletes, in the state directory,
  exactly the files Pest's `--fresh` would: `graph.json`, `affected.json`, `coverage.*`, `fetch-cooldown.json`, and `worker-*`.
- **TIA5. Sub-agents leave the state alone** (SAF5, AGT7). Purging the Tia state, a Tia-off run of the whole suite, and the full Tia run
  belong to the orchestrator.
@endif
