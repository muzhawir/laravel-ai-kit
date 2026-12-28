import pathlib
import re
from dataclasses import dataclass

from ftklib.config_list import ConfigList
from ftklib.upgrade_skill import UpgradeSkill


@dataclass(frozen=True)
class CalloutIgnores:
    """Patterns of required callouts that state no rule (demo-data notes, "read
    this first" pointers), from `config/callout-ignores.txt`."""

    patterns: tuple[re.Pattern[str], ...]

    @classmethod
    def load(cls, path: pathlib.Path | None = None) -> CalloutIgnores:
        """The patterns of `path`; none when the file does not exist."""
        source = path or UpgradeSkill.config_file("callout-ignores.txt")
        if not source.is_file():
            return cls(())
        return cls(
            tuple(
                re.compile(pattern, re.IGNORECASE)
                for pattern in ConfigList.read(source).entries
            )
        )

    def matches(self, text: str) -> bool:
        return any(pattern.search(text) for pattern in self.patterns)
