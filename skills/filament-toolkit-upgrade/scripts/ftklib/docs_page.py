import re
from typing import ClassVar

from ftklib.alert_kind import AlertKind
from ftklib.callout import Callout
from ftklib.callout_ignores import CalloutIgnores
from ftklib.inline_code import InlineCode
from ftklib.markdown_lines import MarkdownLines


class DocsPage:
    """A docs page as every command reads it, and the GitHub alerts on it."""

    ALERT_RE: ClassVar[re.Pattern[str]] = re.compile(
        r"^\s*((?:>\s?)+)\[!([A-Za-z][\w-]*)\]\s*(.*)$"
    )
    INFO_RE: ClassVar[re.Pattern[str]] = re.compile(r"^\s*((?:>\s?)+)\*\*Info\*\*\s*$")
    QUOTE_RE: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(?:>\s?)+(.*)$")
    LIST_ITEM_RE: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(?:[-*+]|\d+\.)\s")
    LEGACY_CALLOUT_RE: ClassVar[re.Pattern[str]] = re.compile(
        r"^\s*</?(Warning|Danger|Tip|Info|Note|Callout)\b"
    )
    EXPORT_RE: ClassVar[re.Pattern[str]] = re.compile(
        r"^\s*export\s+(?:const|default|function)\b"
    )

    def __init__(self, text: str) -> None:
        self.text: str = text
        self.markdown: MarkdownLines = MarkdownLines.of_page(text)

    @classmethod
    def from_published(cls, published: str) -> DocsPage:
        """The published page unchanged, except that inline code spans outside
        fences are unpadded.

        Line numbers stay those of the published page, so `sed -n` on the `fetch`
        output finds what `outline` cites.
        """
        markdown = MarkdownLines.of_page(published)
        lines = (
            line if inside else InlineCode.unpad(line)
            for line, inside in zip(markdown.lines, markdown.fenced, strict=True)
        )
        return cls("\n".join(lines) + "\n")

    def mentions(self, name: str) -> bool:
        return InlineCode.mentions(self.text, name)

    def callouts(self) -> list[Callout]:
        """Every callout outside fenced code: a GitHub alert or `> **Info**`.

        An alert is a `> [!KIND]` line (nested quotes included) plus the lines after
        it up to a blank line, a heading, a fence, or the next callout: `>` lines and
        lazy continuation lines (CommonMark lets a paragraph inside a quote continue
        on a line without `>`). An Info block is a `> **Info**` line followed by its
        quoted body, which becomes the text.
        """
        lines, inside = self.markdown.lines, self.markdown.fenced
        found: list[Callout] = []
        index = 0
        while index < len(lines):
            alert = None if inside[index] else self.ALERT_RE.match(lines[index])
            info = (
                None
                if inside[index] or alert is not None
                else self.INFO_RE.match(lines[index])
            )
            if alert is not None:
                kind = AlertKind.named(alert.group(2))
            else:
                kind = AlertKind.INFO if info is not None else None
            if kind is None:
                index += 1
                continue
            parts, end = ([alert.group(3)] if alert is not None else []), index
            after_text = bool(alert is not None and alert.group(3).strip())
            while end + 1 < len(lines):
                line = lines[end + 1]
                if (
                    inside[end + 1]
                    or not line.strip()
                    or self.ALERT_RE.match(line)
                    or self.INFO_RE.match(line)
                    or MarkdownLines.HEADING_RE.match(line)
                ):
                    break
                if quote := self.QUOTE_RE.match(line):
                    # A bare `>` separates paragraphs of the same alert.
                    parts.append(quote.group(1))
                    after_text = bool(quote.group(1).strip())
                elif after_text and not self.LIST_ITEM_RE.match(line):
                    parts.append(line)  # lazy continuation of the paragraph above
                else:
                    break
                end += 1
            text = InlineCode.unpad(" ".join(" ".join(parts).split()))
            found.append(Callout(kind, index + 1, end + 1, text))
            index = end + 1
        return found

    def required_callouts(self, ignores: CalloutIgnores) -> list[Callout]:
        """IMPORTANT, WARNING, and CAUTION alerts that each need a bullet,
        deduplicated by text."""
        unique: dict[str, Callout] = {}
        for callout in self.callouts():
            if callout.requires_bullet(ignores):
                unique.setdefault(callout.text, callout)
        return list(unique.values())

    def format_problems(self) -> list[str]:
        """Signs that the docs changed their Markdown dialect, so the callout parser
        would miss rules silently."""
        problems: list[str] = []
        for number, line in enumerate(self.markdown.lines, start=1):
            if self.markdown.fenced[number - 1]:
                continue
            alert = self.ALERT_RE.match(line)
            if self.LEGACY_CALLOUT_RE.match(line):
                problems.append(
                    f"line {number}: JSX callout tag the parser does not read: "
                    f"{line.strip()[:60]!r}"
                )
            elif self.EXPORT_RE.match(line):
                problems.append(f"line {number}: JavaScript export in the page body")
            elif alert and AlertKind.named(alert.group(2)) is None:
                problems.append(
                    f"line {number}: unknown alert kind [!{alert.group(2)}]"
                )
        return problems
