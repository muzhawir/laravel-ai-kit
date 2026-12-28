from dataclasses import dataclass


@dataclass(frozen=True)
class RuleFile:
    """The text `sync-structure` writes for one rule file: frontmatter in Contract
    key order, the H1, the official sections, then the conventions part."""

    name: str
    description: str
    paths: list[str]
    references: list[str]
    title: str
    sections: list[str]
    tail: str

    def render(self) -> str:
        lines = [
            "---",
            f"name: {self.name}",
            f'description: "{self.description}"',
            "paths:",
            *(f'    - "{glob}"' for glob in self.paths),
            "references:",
            *(f"    - {url}" for url in self.references),
            "---",
            "",
            f"# {self.title}",
            "",
        ]
        body = "\n\n".join(section.strip("\n") for section in self.sections)
        return "\n".join([*lines, body, "", self.tail.strip("\n"), ""])
