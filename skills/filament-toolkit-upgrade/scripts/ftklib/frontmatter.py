import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import ClassVar

# A frontmatter value: a scalar, a list of scalars, or one level of key: value
# pairs; None for a key written without a value.
type FrontmatterValue = str | list[str] | dict[str, str] | None


@dataclass(frozen=True)
class Frontmatter:
    """The YAML subset the skills use, between `---` lines at the top of a file;
    `body_start` is the 0-based index of the first line after it."""

    TOP_RE: ClassVar[re.Pattern[str]] = re.compile(r"^([\w-]+):\s*(.*)$")
    ITEM_RE: ClassVar[re.Pattern[str]] = re.compile(r"^\s+-\s+(.*)$")
    PAIR_RE: ClassVar[re.Pattern[str]] = re.compile(r"^\s+([\w-]+):\s*(.*)$")

    values: dict[str, FrontmatterValue]
    body_start: int
    errors: list[str]

    @classmethod
    def parse(cls, lines: Sequence[str]) -> Frontmatter:
        if not lines or lines[0].strip() != "---":
            return cls({}, 0, ["missing frontmatter"])
        end = next(
            (index for index in range(1, len(lines)) if lines[index].strip() == "---"),
            None,
        )
        if end is None:
            return cls({}, 0, ["unterminated frontmatter"])
        values: dict[str, FrontmatterValue] = {}
        errors: list[str] = []
        key: str | None = None
        for number in range(1, end):
            raw = lines[number]
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            top = cls.TOP_RE.match(raw)
            item = cls.ITEM_RE.match(raw)
            pair = cls.PAIR_RE.match(raw)
            current = values.get(key) if key else None
            if top:
                name = top.group(1)
                value = top.group(2).strip()
                values[name] = cls._unquote(value) if value else None
                key = name
            elif item and key and isinstance(current, (list, type(None))):
                values[key] = [*(current or []), cls._unquote(item.group(1))]
            elif pair and key and isinstance(current, (dict, type(None))):
                values[key] = {
                    **(current or {}),
                    pair.group(1): cls._unquote(pair.group(2)),
                }
            else:
                errors.append(
                    f"line {number + 1}: unparseable frontmatter: {raw.strip()!r}"
                )
        return cls(values, end + 1, errors)

    def keys(self) -> list[str]:
        return list(self.values)

    def string(self, key: str) -> str | None:
        value = self.values.get(key)
        return value if isinstance(value, str) else None

    def strings(self, key: str) -> list[str]:
        value = self.values.get(key)
        return value if isinstance(value, list) else []

    def mapping(self, key: str) -> dict[str, str]:
        value = self.values.get(key)
        return value if isinstance(value, dict) else {}

    @staticmethod
    def _unquote(value: str) -> str:
        value = value.strip()
        if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
            return value[1:-1]
        return value
