# Workflow: Audit

Use before trusting a rule file written by someone else, after any bulk rewrite, and as the check at the end of `markdown/procedures/write-official.md`. Goal: every official bullet is true to its page, no rule of the page is missing, and every convention still holds in the host code.

1. **Side by side.** Run `python3 -I "$U/scripts/ftk.py" review --skill "$K" --rule <file>` (add `--section '<H2 title>'` to narrow). Each section prints its `RULE` lines above the page's `PAGE` outline.
2. **Fidelity.** For every `RULE`, find the `PAGE` line it comes from and confirm it keeps that line's condition and strength. A bullet with no source line, one that drops an "only when", or one that turns "you can" into "use" is wrong: rewrite it with `markdown/procedures/write-official.md` or remove it. Read the page with `fetch` and `sed -n` where the outline is not enough.
3. **Coverage.** Every `[IMPORTANT]`, `[WARNING]`, and `[CAUTION]` line, every `PAGE` line under a security or authorization heading, and every "must", "cannot", or "does not" constraint is covered by a `RULE`, or fails `markdown/procedures/write-official.md` step 2 for a reason you can state. Add the missing bullets with that procedure.
4. **Noise.** Remove bullets that restate generator trivia, demo notes, or cosmetic defaults.
5. **Conventions.** Check every convention of the file against the current host code with `usage` and `git grep`, and against the host's own rules:
    - the code no longer follows it: ask the user whether the convention is outdated or the code is wrong; report the files;
    - it breaks an official bullet or a host rule: it is a defect (`markdown/procedures/extract-conventions.md` step 3), so report it and propose its removal or rewrite;
    - it loosens an official bullet: rewrite it so it only extends or tightens (Contract 12).
6. **Finish** with `markdown/procedures/finish.md` (patch bump; minor when a convention was removed). Report the bullets removed and added with their page lines, and each convention found outdated, defective, or loosening.
