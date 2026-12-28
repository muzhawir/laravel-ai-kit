from dataclasses import dataclass

from ftklib.heading import Heading


@dataclass(frozen=True)
class Section:
    """One official H2 of a rule file: its heading, cited URL, and where its rule
    lines start and end."""

    heading: Heading
    end: int
    references: list[str]
    reference_error: str | None
    body_start: int

    @property
    def title(self) -> str:
        return self.heading.text

    @property
    def url(self) -> str | None:
        return self.references[0] if self.references else None
