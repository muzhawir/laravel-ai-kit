import pathlib
from collections.abc import Iterable
from dataclasses import dataclass

from ftklib.config_list import ConfigList
from ftklib.doc_link import DocLink
from ftklib.docs_site import DocsSite
from ftklib.upgrade_skill import UpgradeSkill


@dataclass(frozen=True)
class Exclusions:
    """llms.txt pages deliberately not covered (`config/exclusions.txt`): each entry
    is a page path relative to the v5 docs, or a folder ending in `/`."""

    entries: tuple[str, ...]

    @classmethod
    def load(cls, path: pathlib.Path | None = None) -> Exclusions:
        return cls(
            ConfigList.read(path or UpgradeSkill.config_file("exclusions.txt")).entries
        )

    def excludes(self, url: str) -> bool:
        relative = DocsSite.relative(url)
        return any(
            relative == entry or (entry.endswith("/") and relative.startswith(entry))
            for entry in self.entries
        )

    def covered(self, links: Iterable[DocLink]) -> list[DocLink]:
        return [link for link in links if not self.excludes(link.url)]
