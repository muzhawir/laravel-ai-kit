import re
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class QuoteBlock:
    """A `> References:` or `> Extends:` block: its items, the first line after it,
    and an error message or None.

    One item is written inline (`> Extends: [Overview](#overview)`); two or more as
    a list: `> Extends:`, a bare `>` line, then one `> - <item>` line per item.
    """

    items: list[str]
    end: int
    error: str | None

    @staticmethod
    def starts(line: str, label: str) -> bool:
        return line == f"> {label}:" or line.startswith(f"> {label}: ")

    @classmethod
    def parse(
        cls, lines: Sequence[str], first: int, end: int, label: str
    ) -> QuoteBlock:
        """The block starting at line `first`, read up to line `end` at most."""
        prefix = f"> {label}:"
        if lines[first] != prefix:
            return cls([lines[first][len(prefix) :].strip()], first + 1, None)
        if first + 1 >= end or lines[first + 1] != ">":
            return cls(
                [],
                first + 1,
                f"must put a bare '>' line after '{prefix}' (run Prettier)",
            )
        cursor = first + 2
        items: list[str] = []
        while cursor < end and lines[cursor].startswith(">"):
            if match := re.match(r"^> - (.+)$", lines[cursor]):
                items.append(match.group(1).strip())
            cursor += 1
        if len(items) <= 1:
            return cls(
                items, cursor, f"must write a single item inline: '{prefix} <item>'"
            )
        return cls(items, cursor, None)
