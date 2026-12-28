"""Texts shared by the tests: a valid rule file and a published docs page."""

import textwrap

from ftklib.docs_site import DocsSite

BASE = DocsSite.BASE

VALID_RULE = textwrap.dedent(
    f"""\
    ---
    name: tables
    description: "Rules for tables."
    paths:
        - "app/Tables/*.php"
    references:
        - {BASE}tables/overview.md
        - {BASE}tables/columns/text.md
    ---

    # Tables

    ## Overview

    > References: {BASE}tables/overview.md

    - Call `->deferLoading()` on slow tables.

    ## Columns: Text column

    > References: {BASE}tables/columns/text.md

    No rules beyond the reference.

    ---

    ## Project Conventions

    ### Defer every table

    > Extends: [Overview](#overview)

    - End every table with `->deferLoading()`.
    """
)

# The shape of a published docs page: H1, notice blockquote, padded inline code,
# GitHub alerts.
PAGE = textwrap.dedent(
    """\
    # Import action

    > Filament 5.x documentation
    > Source: https://filamentphp.com/docs/5.x/actions/import.md

    ## Introduction

    You may use the ` ImportAction ` like so:

    ```php
    use Filament\\Actions\\ImportAction;
    ```

    > [!NOTE]
    > If you're using PostgreSQL, make sure the ` data ` column uses ` json() `.

    ## Authorization

    > [!CAUTION]
    > Importing does not automatically check model policies.
    > Call ` authorize() ` on each record.

    Plain sentence.

    > [!WARNING]
    > This protection is **opt in** and disabled by default.
    """
)
