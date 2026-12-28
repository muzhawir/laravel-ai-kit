from enum import StrEnum


class AlertKind(StrEnum):
    """The callout kinds the docs use: the GitHub alerts and the `> **Info**` block."""

    NOTE = "NOTE"
    TIP = "TIP"
    INFO = "INFO"
    IMPORTANT = "IMPORTANT"
    WARNING = "WARNING"
    CAUTION = "CAUTION"

    @property
    def requires_bullet(self) -> bool:
        """Whether the alert states a constraint, a risk, or something the reader
        must know, so its official section needs a bullet for it."""
        return self in {AlertKind.IMPORTANT, AlertKind.WARNING, AlertKind.CAUTION}

    @classmethod
    def named(cls, name: str) -> AlertKind | None:
        """The kind written as `[!name]` (any case), or None for an unknown one."""
        return next((kind for kind in cls if kind.value == name.upper()), None)
