# Workflow: Add a Convention

Use when the user names one convention to add or change. Goal: the convention lands in the right rule file, extends or tightens one official section without contradicting it, and is backed by the code or by the user's explicit decision.

1. **Target.** Read the rule file's frontmatter and the official section the convention builds on; that H2 is the Extends target. When no official section fits, ask the user which one it extends.
2. **Against the official text.** An official bullet already requiring it: report `DUPLICATE` and stop. One saying the opposite, or the convention loosening one: report `CONFLICT` with both texts and stop; a convention never overrides an official rule.
3. **Against the host's rules.** When the convention would break one of the host project's own rules (Ground Rule 1), report the rule and stop.
4. **Against other conventions.** Search every rule file (`grep -n "<method>(" "$K"/rules/*.md`). When another convention conflicts, ask the user which one stays.
5. **Against the code.** Measure it with `python3 -I "$U/scripts/ftk.py" usage --skill "$K" --rule <file>` and report the N/M of the relevant tokens. When the code does not follow it yet, list the files that do not, and add it only after the user confirms; it then describes a target, not the current state, and the report says so.
6. **Draft** it with `markdown/procedures/extract-conventions.md` step 4, show the draft, and wait for approval.
7. **Insert** it into `## Project Conventions` in the order of the official sections it extends, replacing `None.` when present.
8. **Finish** with `markdown/procedures/finish.md` (minor bump for a new convention, patch for a changed one). Report the convention and its N/M evidence.
