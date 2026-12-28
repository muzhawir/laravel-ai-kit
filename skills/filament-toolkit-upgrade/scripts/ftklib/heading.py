import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Heading:
    """A Markdown heading; `index` is its 0-based line number."""

    index: int
    level: int
    text: str

    @property
    def anchor(self) -> str:
        return self.slug(self.text)

    @staticmethod
    def slug(text: str) -> str:
        """GitHub-style anchor: lowercase, punctuation other than `-` removed,
        spaces to `-`."""
        return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")
