import pathlib
from dataclasses import dataclass


@dataclass(frozen=True)
class ConfigList:
    """The entries of a config file: its non-empty lines, stripped, without `#`
    comment lines (indented ones included)."""

    entries: tuple[str, ...]

    @classmethod
    def read(cls, path: pathlib.Path) -> ConfigList:
        lines = path.read_text(encoding="utf-8").splitlines()
        return cls(
            tuple(
                line.strip()
                for line in lines
                if line.strip() and not line.lstrip().startswith("#")
            )
        )
