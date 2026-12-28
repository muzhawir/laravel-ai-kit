import re
from collections.abc import Sequence
from typing import ClassVar

from ftklib.heading import Heading


class MarkdownLines:
    """The lines of a Markdown text, each known to be inside or outside fenced
    code."""

    FENCE_OPEN_RE: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(`{3,}|~{3,})")
    QUOTE_PREFIX_RE: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(?:>\s?)+")
    HEADING_RE: ClassVar[re.Pattern[str]] = re.compile(r"^(#{1,6}) (.+?)\s*$")

    def __init__(self, lines: Sequence[str]) -> None:
        self.lines: tuple[str, ...] = tuple(lines)
        self.fenced: tuple[bool, ...] = self._fenced(self.lines)

    @classmethod
    def of_page(cls, text: str) -> MarkdownLines:
        """Lines split on `\\n` only, as `sed -n` counts them; `str.splitlines`
        also splits on U+2028 and form feeds."""
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        return cls([line.removesuffix("\r") for line in lines])

    def headings(self, start: int = 0) -> list[Heading]:
        """Headings outside fenced code blocks, from line `start` on."""
        found: list[Heading] = []
        for index in range(start, len(self.lines)):
            if not self.fenced[index] and (
                match := self.HEADING_RE.match(self.lines[index])
            ):
                found.append(Heading(index, len(match.group(1)), match.group(2)))
        return found

    @classmethod
    def _fenced(cls, lines: Sequence[str]) -> tuple[bool, ...]:
        """For each line, whether it belongs to a fenced code block (fence lines
        included).

        A fence closes only on a line holding nothing but the same character, at
        least as many times as the opening fence, so a ```` block may contain ```
        lines. A fence inside a blockquote (`> ```js`) counts too.
        """
        marks: list[bool] = []
        opener = ""
        for raw in lines:
            line = cls.QUOTE_PREFIX_RE.sub("", raw)
            if opener:
                marks.append(True)
                stripped = line.strip()
                if (
                    stripped
                    and set(stripped) == {opener[0]}
                    and len(stripped) >= len(opener)
                ):
                    opener = ""
            elif match := cls.FENCE_OPEN_RE.match(line):
                marks.append(True)
                opener = match.group(1)
            else:
                marks.append(False)
        return tuple(marks)
