import pathlib
import re
from typing import ClassVar

from ftklib.rule_doc import RuleDoc


class OfficialMentions:
    """Method name -> `file.md#anchor` of the first official section mentioning
    `name(`.

    Sections of the rule file under study win over other files. A mention found only
    in another file is prefixed with `?`: the same method name may belong to an
    unrelated API there (`->lazyLoaded()` of a table versus of a child schema).
    """

    CALL_RE: ClassVar[re.Pattern[str]] = re.compile(r"(\w+)\(")

    def __init__(self, skill: pathlib.Path, rule: str) -> None:
        self._skill: pathlib.Path = skill
        self._rule: str = rule

    def by_method(self) -> dict[str, str]:
        paths = sorted(
            (self._skill / "rules").glob("*.md"),
            key=lambda path: (path.stem != self._rule, path.name),
        )
        found: dict[str, str] = {}
        for path in paths:
            doc = RuleDoc.parse(path)
            prefix = "" if path.stem == self._rule else "?"
            for section in doc.sections:
                text = doc.text(section.heading.index, section.end)
                for call in self.CALL_RE.finditer(text):
                    found.setdefault(
                        call.group(1), f"{prefix}{path.name}#{section.heading.anchor}"
                    )
        return found
