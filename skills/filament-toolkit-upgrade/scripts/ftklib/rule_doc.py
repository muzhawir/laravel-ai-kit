import pathlib
import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import ClassVar

from ftklib.convention import Convention
from ftklib.frontmatter import Frontmatter
from ftklib.heading import Heading
from ftklib.markdown_lines import MarkdownLines
from ftklib.quote_block import QuoteBlock
from ftklib.section import Section


@dataclass(frozen=True)
class RuleDoc:
    """A parsed rules/<name>.md file. All indexes are 0-based line numbers of
    `lines`."""

    CONVENTIONS_TITLE: ClassVar[str] = "Project Conventions"
    NO_RULES: ClassVar[str] = "No rules beyond the reference."
    NO_CONVENTIONS: ClassVar[str] = "None."
    KEYS: ClassVar[tuple[str, ...]] = ("name", "description", "paths", "references")
    # An official section or the conventions part is an H2, one convention an H3.
    SECTION_LEVEL: ClassVar[int] = 2
    CONVENTION_LEVEL: ClassVar[int] = 3
    LINK_RE: ClassVar[re.Pattern[str]] = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")

    path: pathlib.Path
    lines: list[str]
    frontmatter: Frontmatter
    headings: list[Heading]
    sections: list[Section]
    conventions_heading: Heading | None
    separator: int | None
    conventions: list[Convention]
    errors: list[str]

    @classmethod
    def parse(cls, path: pathlib.Path, text: str | None = None) -> RuleDoc:
        lines = (
            text if text is not None else path.read_text(encoding="utf-8")
        ).splitlines()
        frontmatter = Frontmatter.parse(lines)
        errors = list(frontmatter.errors)
        headings = MarkdownLines(lines).headings(frontmatter.body_start)
        conventions_headings = [
            h
            for h in headings
            if h.level == cls.SECTION_LEVEL and h.text == cls.CONVENTIONS_TITLE
        ]
        conventions_heading = (
            conventions_headings[0] if len(conventions_headings) == 1 else None
        )
        if len(conventions_headings) > 1:
            errors.append(f"exactly one '## {cls.CONVENTIONS_TITLE}' allowed")
        separator = cls._separator(lines, conventions_heading, frontmatter.body_start)
        official_end = cls._official_end(separator, conventions_heading, len(lines))
        return cls(
            path,
            lines,
            frontmatter,
            headings,
            cls._parse_sections(lines, headings, official_end),
            conventions_heading,
            separator,
            cls._parse_conventions(lines, headings, conventions_heading),
            errors,
        )

    @property
    def name(self) -> str:
        return self.path.stem

    @property
    def body_start(self) -> int:
        return self.frontmatter.body_start

    @property
    def references(self) -> list[str]:
        return self.frontmatter.strings("references")

    @property
    def paths(self) -> list[str]:
        return self.frontmatter.strings("paths")

    @property
    def official_end(self) -> int:
        return self._official_end(
            self.separator, self.conventions_heading, len(self.lines)
        )

    @property
    def anchors(self) -> set[str]:
        return {section.heading.anchor for section in self.sections}

    def text(self, start: int, end: int) -> str:
        return "\n".join(self.lines[start:end])

    def section_lines(self, section: Section) -> list[str]:
        return self.lines[section.body_start : section.end]

    def conventions_body(self) -> list[str]:
        start = (
            self.conventions_heading.index + 1
            if self.conventions_heading
            else len(self.lines)
        )
        return self.lines[start:]

    @classmethod
    def _separator(
        cls, lines: Sequence[str], conventions_heading: Heading | None, body_start: int
    ) -> int | None:
        """The `---` line before the conventions H2, when a blank line surrounds it."""
        if conventions_heading is None:
            return None
        previous = conventions_heading.index - 1
        while previous > body_start and not lines[previous].strip():
            previous -= 1
        if (
            lines[previous] == "---"
            and not lines[previous - 1].strip()
            and previous < conventions_heading.index - 1
        ):
            return previous
        return None

    @staticmethod
    def _official_end(
        separator: int | None, conventions_heading: Heading | None, line_count: int
    ) -> int:
        """First line after the official sections: the `---` separator, else the
        conventions H2, else EOF."""
        if separator is not None:
            return separator
        return conventions_heading.index if conventions_heading else line_count

    @classmethod
    def _parse_sections(
        cls, lines: Sequence[str], headings: Sequence[Heading], official_end: int
    ) -> list[Section]:
        official_h2 = [
            h
            for h in headings
            if h.level == cls.SECTION_LEVEL and h.index < official_end
        ]
        sections: list[Section] = []
        for position, heading in enumerate(official_h2):
            end = (
                official_h2[position + 1].index
                if position + 1 < len(official_h2)
                else official_end
            )
            sections.append(cls._parse_section(lines, heading, end))
        return sections

    @classmethod
    def _parse_section(
        cls, lines: Sequence[str], heading: Heading, end: int
    ) -> Section:
        first = cls._next_content(lines, heading.index, end)
        if first is None or not QuoteBlock.starts(lines[first], "References"):
            return Section(
                heading,
                end,
                [],
                "must be followed by '> References: <url>'",
                heading.index + 1,
            )
        block = QuoteBlock.parse(lines, first, end, "References")
        error = block.error
        if error is None and (
            len(block.items) != 1 or not re.fullmatch(r"\S+", block.items[0])
        ):
            error = "must cite exactly one reference, inline: '> References: <url>'"
        return Section(
            heading, end, block.items if error is None else [], error, block.end
        )

    @classmethod
    def _parse_conventions(
        cls,
        lines: Sequence[str],
        headings: Sequence[Heading],
        conventions_heading: Heading | None,
    ) -> list[Convention]:
        if conventions_heading is None:
            return []
        h3 = [
            h
            for h in headings
            if h.index > conventions_heading.index and h.level == cls.CONVENTION_LEVEL
        ]
        conventions: list[Convention] = []
        for position, heading in enumerate(h3):
            end = h3[position + 1].index if position + 1 < len(h3) else len(lines)
            conventions.append(cls._parse_convention(lines, heading, end))
        return conventions

    @classmethod
    def _parse_convention(
        cls, lines: Sequence[str], heading: Heading, end: int
    ) -> Convention:
        first = cls._next_content(lines, heading.index, end)
        if first is None or not QuoteBlock.starts(lines[first], "Extends"):
            return Convention(heading, end, None, [])
        block = QuoteBlock.parse(lines, first, end, "Extends")
        links_per_item = [
            [link.group(1) for link in cls.LINK_RE.finditer(item)]
            for item in block.items
        ]
        error = block.error
        if error is None and any(len(links) != 1 for links in links_per_item):
            error = (
                "must hold one link per item; list two or more links as "
                "'> - [<Heading>](#<anchor>)' lines"
            )
        links = [link for item_links in links_per_item for link in item_links]
        return Convention(heading, end, first, links, block.end, error)

    @staticmethod
    def _next_content(lines: Sequence[str], index: int, end: int) -> int | None:
        for candidate in range(index + 1, end):
            if lines[candidate].strip():
                return candidate
        return None
