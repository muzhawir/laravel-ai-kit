from dataclasses import dataclass

from ftklib.docs_site import DocsSite


@dataclass(frozen=True)
class DocLink:
    """A v5 docs page as llms.txt lists it."""

    title: str
    url: str

    @property
    def relative(self) -> str:
        return DocsSite.relative(self.url)

    @property
    def rule_name(self) -> str:
        return DocsSite.rule_name(self.url)

    @property
    def heading(self) -> str:
        """H2 title: the llms.txt title, prefixed with the subgroup for pages three
        levels deep (`tables/columns/text.md`)."""
        parts = self.relative.removesuffix(".md").split("/")
        if len(parts) != DocsSite.SUBGROUP_DEPTH:
            return self.title
        return f"{parts[1].replace('-', ' ').capitalize()}: {self.title}"
