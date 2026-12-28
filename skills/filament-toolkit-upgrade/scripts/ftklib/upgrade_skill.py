import pathlib
from typing import ClassVar, final


@final
class UpgradeSkill:
    """The filament-toolkit-upgrade skill directory this package belongs to."""

    DIR: ClassVar[pathlib.Path] = pathlib.Path(__file__).resolve().parents[2]

    @classmethod
    def config_file(cls, name: str) -> pathlib.Path:
        return cls.DIR / "config" / name
