# Derive Project Conventions

Input: one rule file whose official sections are complete, and the host code its `paths` cover. Output: that file's `## Project Conventions`, approved by the user.

A convention records a decision the host code already embodies, so the next change follows it. Two things make a candidate unfit, however common it is in the code: it breaks an official rule or one of the host's own rules (then it is a defect to report), or it only restates what Filament generates or an official bullet already requires. Frequency shows that code agrees, never that it is right.

Existing conventions are the host's accumulated decisions, often invisible to token counts (a helper-backed pattern, a threshold, a layout ladder). Start from them: re-check each against the code (steps 3–4) and keep it unless the code or the user says otherwise; then add new candidates from the inventory.

## 1. Inventory

Run `python3 -I "$U/scripts/ftk.py" usage --skill "$K" --rule <name>`. When a glob of the rule's `paths` matches many files unrelated to the rule (for example `app/Filament/**/*.php` for notifications), add `--only '<regex of the rule's core call>'`.

Each row is a code token (a method call `->name()` or `->name(<args>)`, a static call `Class::name()`, an override `function name()`, a static property `static $name`, a trait `use Name; (trait)`, a parent `extends Name`, or an interface `implements Name`) with `N/M` per glob: N files of that glob contain it, out of M. Rows below `--min-share` (default `0.5`) of every glob are omitted. The last column names the first official section mentioning the method; a `?` prefix means only another rule file mentions it, and the same name may belong to an unrelated API there (`->lazyLoaded()` of a table versus a child schema), so confirm before using it as the Extends target. The final line lists the host's Filament helper classes those files import.

## 2. Mark

For every row and every glob column: `CONSISTENT` when N/M ≥ 0.9 and M ≥ 2; `MIXED` when 0.5 ≤ N/M < 0.9.

Before trusting a low N/M, open two files of that glob:

- A relation manager that sets `$relatedResource` inherits the related resource's form, infolist, and table, so `0/M` on a table token means inherited, not excluded.
- A glob mixing shapes (simple resources with an inline `table()`, standard ones delegating to a `Tables/` class) dilutes N/M; count only the files that hold the code.

Drop a row when it is the shape Filament's generators produce (`extends <Filament class>`, `static $model`, `static $resource`, `function form()`, `function table()`, `function infolist()`, `function getPages()`, `function configure()`) or a bare `<Component>::make()`; keep that component's `->method()` rows. When `->name()` and `->name(<args>)` have the same N/M, keep only the `->name(<args>)` row.

## 3. Group and Judge

Merge rows that express one decision into one candidate: rows used together for one purpose (`->persistSearchInSession()`, `->persistSortInSession()`, `->persistFiltersInSession()` become "Persist table state in the session"), or a helper call and the rows it replaces. Make one candidate per helper class from the final line that two or more scanned files call: the convention is the pattern the helper implements.

For each candidate, open the first two matching files (`git grep -l -F -- '<token>' -- ':(glob)<glob>' | head -2`; `-F` because tokens such as `->paginated([10, 25])` hold regex characters), read how the token is used, and record:

- **Scope:** the glob it holds for (`resource tables`, not "all tables", when relation managers show 0/M).
- **Evidence:** the N/M values from the usage output and the files you opened.
- **Class**, the first that fits:
    - `DEFECT`: the pattern breaks an official bullet of any rule file, or a rule of the host project (its instruction and guideline files; Ground Rule 1). Do not write it; report it with one `file:line` and the rule it breaks.
    - `DUPLICATE`: an official bullet already requires exactly this. Do not write it.
    - `TIGHTENS`: the code always does what the docs leave optional (a guard "when users are untrusted", an opt-in protection, a check the page says you "should" add), or a host rule requires it. Write it as a convention that makes the option mandatory, stating the risk it closes.
    - `CONSISTENT` or `MIXED`, as marked in step 2.

## 4. Draft

For every `TIGHTENS`, `CONSISTENT`, and `MIXED` candidate, draft the convention as it will be written:

- H3 name as an imperative phrase.
- An Extends block to the official section it builds on: the usage row's last column when it is not `-`; another rule file's section as `[<Heading>](<file>.md#<anchor>)`. One link inline; two or more as `> Extends:`, a bare `>` line, then one `> - [...](...)` line per link. Re-read that section and confirm the convention neither contradicts nor loosens it.
- For `TIGHTENS`, an optional one-sentence context line before the bullets naming the risk the official option leaves open.
- Bullets in the style of `markdown/procedures/write-official.md` step 3, naming the scope and the exact values the code uses (thresholds, widths, formats, method arguments); "make X consistent" without the values is not a convention.
- A table or a `php` example only when the rule is a mapping or a shape bullets cannot state, showing only the lines the rule is about.
- Universal wording: example models are `Post`, `Comment`, `Category`, `Tag`, `Author`, `User`. Never copy host class names, string literals, labels, or translations; describe them ("an explicit label for every timestamp column"). Prescriptive names for helpers and folders are allowed ("put the query in `{Resource}/Helpers/{Name}Helper.php`").
- A `MIXED` candidate becomes a convention only when the user confirms it; say which files do not follow it yet.

## 5. Stop for Review

Present this table and wait. Write nothing to the rule file before the user answers.

| # | Class | Candidate | Scope | Evidence (N/M, files read) | Proposed text | Extends |
| --- | --- | --- | --- | --- | --- | --- |

List `DEFECT` and `DUPLICATE` candidates after the proposals, each `DEFECT` with its `file:line` and the rule it breaks.

## 6. Write

1. Replace the body of `## Project Conventions` (the line `None.` or the earlier conventions) with the approved conventions, ordered like the official sections they extend. With none approved, the body is exactly `None.`
2. Run `python3 -I "$U/scripts/ftk.py" validate --skill "$K" --offline` and fix every error naming this file.
