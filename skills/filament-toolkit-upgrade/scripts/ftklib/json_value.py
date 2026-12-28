import pathlib
from dataclasses import dataclass, replace
from typing import cast

# About 6 ms to import, and only the Composer and Packagist readers need it.
lazy import json

from ftklib.ftk_error import FtkError


@dataclass(frozen=True)
class JsonValue:
    """A decoded JSON value, read through methods that check its shape; `what`
    names it in error messages."""

    raw: object
    what: str

    @classmethod
    def parse(cls, text: str, source: str) -> JsonValue:
        try:
            return cls(cast("object", json.loads(text)), source)
        except json.JSONDecodeError as error:
            raise FtkError(f"{source} is not valid JSON: {error}") from error

    @classmethod
    def read(cls, path: pathlib.Path) -> JsonValue:
        try:
            text = path.read_text(encoding="utf-8")
        except FileNotFoundError as error:
            raise FtkError(f"{path} not found") from error
        return cls.parse(text, str(path))

    def named(self, what: str) -> JsonValue:
        return replace(self, what=what)

    def as_object(self) -> dict[str, object]:
        if not isinstance(self.raw, dict):
            raise FtkError(f"{self.what} is not a JSON object")
        # JSON object keys are always strings.
        return cast("dict[str, object]", self.raw)

    def as_list(self) -> list[object]:
        if not isinstance(self.raw, list):
            raise FtkError(f"{self.what} is not a JSON array")
        return cast("list[object]", self.raw)

    def member(self, key: str, what: str, default: object = None) -> JsonValue:
        """The value under `key` of this object, or `default` when it has none."""
        return JsonValue(self.as_object().get(key, default), what)
