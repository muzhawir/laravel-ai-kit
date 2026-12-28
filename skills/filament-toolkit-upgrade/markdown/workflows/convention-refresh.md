# Workflow: Convention Refresh

Use when the host code changed its conventions and the user names the rule files to refresh. Goal: each named file's `## Project Conventions` describes what the code does now, with no defect recorded as a convention.

1. Run `markdown/procedures/extract-conventions.md` for each named rule file, one file per user review: finish its step 5 review and step 6 write before starting the next file.
2. Finish with `markdown/procedures/finish.md`: minor bump when a convention was added or removed, otherwise patch. Report, per file, the conventions added, rewritten, and removed, and the `DEFECT` candidates with their `file:line`.
