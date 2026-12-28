import re
from typing import ClassVar, final


@final
class InlineCode:
    """Inline code spans, and method names written as calls or code spans."""

    SPAN_RE: ClassVar[re.Pattern[str]] = re.compile(r"`([^`\n]*)`")

    @classmethod
    def spans(cls, text: str) -> list[str]:
        """The content of every code span in `text`."""
        return [span.group(1) for span in cls.SPAN_RE.finditer(text)]

    @classmethod
    def unpad(cls, line: str) -> str:
        """`` ` json() ` `` -> `` `json()` ``: the docs pad every code span with one
        space on each side."""

        def unpad_span(match: re.Match[str]) -> str:
            inner = match.group(1)
            if inner.startswith(" ") and inner.endswith(" ") and inner.strip():
                inner = inner[1:-1]
            return f"`{inner}`"

        return cls.SPAN_RE.sub(unpad_span, line)

    @staticmethod
    def mentions(text: str, name: str) -> bool:
        """Whether `text` names the method or function `name`: `name(` as a whole
        word, or a code span holding it."""
        word = re.escape(name)
        return bool(
            re.search(rf"(?<![\w$]){word}\s*\(", text)
            or re.search(rf"`\s*(?:->|::)?{word}(?:\(\))?\s*`", text)
        )
