---
name: <file name without .md>
description: "<One sentence starting with 'Rules for', no double quotes inside.>"
paths:
    - "<git glob matching the host files this rule governs; each must match at least one tracked file>"
references:
    - https://filamentphp.com/docs/5.x/<group>/<page>.md
    - https://filamentphp.com/docs/5.x/<group>/<next-page>.md
---

# <Title>

## <Page title from llms.txt; three-level pages get the prefix "<Subgroup>: ">

> References: https://filamentphp.com/docs/5.x/<group>/<page>.md

- Import `<Fully\Qualified\Class>`.
- <Imperative rule with `->method()` in inline code, keeping the page's conditions and strength.>
- <One bullet per IMPORTANT, WARNING, or CAUTION callout of the page.>

## <Next page title>

> References: https://filamentphp.com/docs/5.x/<group>/<next-page>.md

No rules beyond the reference.

---

## Project Conventions

### <Convention name as an imperative phrase>

> Extends:
>
> - [<Official heading>](#<official-heading-anchor>)
> - [<Heading in another file>](<file>.md#<anchor>)

<Optional one-sentence context: the scope, or the reason when the bullets alone would not show it.>

- <Imperative rule naming the scope and the exact values the code uses.>
- <Cross-reference to another convention as `<file>.md` → "<Convention name>".>

<Optional: one table when the rule is a mapping, or one `php` example showing only the lines of the shape.>

### <Tightening convention: make the optional guard mandatory>

> Extends: [<Official heading>](#<official-heading-anchor>)

<One sentence naming the risk the official option leaves open, e.g. records a user may not see reach an export.>

- <Always or never rule that is stricter than the official bullet, never looser.>
