from dataclasses import dataclass

from ftklib.heading import Heading


@dataclass(frozen=True)
class Convention:
    """One H3 under `## Project Conventions`, with its `> Extends:` block."""

    heading: Heading
    end: int
    extends_line: int | None
    links: list[str]
    extends_end: int | None = None
    extends_error: str | None = None
