# Workflow: Full Rebuild

Use only when the Rule File Contract changes (a major version of this skill), or when the user asks to rebuild every rule file. Goal: every rule file satisfies the new Contract, every official section is rewritten from its page, and every convention is carried over, re-checked, or dropped with the user's consent.

Conventions are the host's accumulated decisions: carry each over and re-check it, never re-derive the set from scratch and lose the ones token counts cannot see.

1. **Safety.** Confirm `git -C "$K" status --short .` succeeds and prints nothing, so version control can restore every rule file; when it prints anything, stop and ask the user. Copy `$K/rules/` to `$T/rules-before/` and confirm the copy holds every file (`diff -r "$K/rules" "$T/rules-before"` prints nothing).
2. **Skeleton.** Delete `$K/rules/`, run `python3 -I "$U/scripts/ftk.py" sync-structure --skill "$K"`, then fill `description` and `paths` in every file (Contract 1) and make the Rule Index of `$K/SKILL.md` link exactly these files.
3. **Official sections.** Write every official section with `markdown/procedures/write-official.md`, one file at a time, then run `markdown/workflows/audit.md` steps 1–4 on that file.
4. **Conventions.** For each file, restore its conventions from `$T/rules-before/`, re-checked with `markdown/procedures/extract-conventions.md` steps 1–5 (the step 1 inventory is the evidence step 3 needs) (a convention whose Extends target was renamed points at the new anchor), one file per user review. Add new candidates only after the carried-over ones are settled.
5. **Finish** with `markdown/procedures/finish.md` (major bump of `$K`). Report the files rebuilt, the conventions carried over, each convention dropped or rewritten with the user's reason, and the defects found in host code.
