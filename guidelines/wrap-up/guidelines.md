# Wrap-up (WRP)

The `/wrap-up` skill closes a task: rule reviews (including `/testing-best-practices`), Duster, PHPStan, type coverage, then the default
test run (RUN1). `/wrap-up pr`, the last wrap-up before a pull request to `main`, runs the pull-request gate (RUN7) instead. Each rule has
an ID (e.g. WRP1) for reports to cite and names the principles it rests on.

- **WRP1. Offer `/wrap-up` before the topic changes** (WRK1, VER8). When the user moves to a different feature, module, or problem while
  the previous task's changes have not gone through `/wrap-up`, end the reply with exactly this block (the line in the user's language):

  ```
  ---
  >> wrap-up: <previous task> looks done and we are moving to <new topic>. Run /wrap-up first?
  ```

  Offer it once per task; if the user declines, do not repeat it.
