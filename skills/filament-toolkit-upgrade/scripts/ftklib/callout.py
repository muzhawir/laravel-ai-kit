import re
from dataclasses import dataclass

from ftklib.alert_kind import AlertKind
from ftklib.callout_ignores import CalloutIgnores
from ftklib.inline_code import InlineCode


@dataclass(frozen=True)
class Callout:
    """A callout on a docs page: a GitHub alert or an Info block, with its 1-based
    line span."""

    kind: AlertKind
    line: int
    end_line: int
    text: str

    @property
    def methods(self) -> frozenset[str]:
        """Methods the callout names: `->name(` or `::name(` anywhere, or a code
        span starting with `name(`."""
        names = {call.group(1) for call in re.finditer(r"(?:->|::)(\w+)\(", self.text)}
        for span in InlineCode.spans(self.text):
            if match := re.match(r"(\w+)\(", span.strip()):
                names.add(match.group(1))
        return frozenset(names)

    def requires_bullet(self, ignores: CalloutIgnores) -> bool:
        return self.kind.requires_bullet and not ignores.matches(self.text)
