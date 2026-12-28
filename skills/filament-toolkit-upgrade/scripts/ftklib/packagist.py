import re
from typing import ClassVar

from ftklib.ftk_error import FtkError
from ftklib.http_client import HttpClient
from ftklib.json_value import JsonValue


class Packagist:
    """The filament/filament releases Packagist lists."""

    URL: ClassVar[str] = "https://repo.packagist.org/p2/filament/filament.json"
    STABLE_5_RE: ClassVar[re.Pattern[str]] = re.compile(r"^v?5\.(\d+)\.(\d+)$")

    def __init__(self, http: HttpClient) -> None:
        self._http: HttpClient = http

    @classmethod
    def versions(cls, text: str) -> list[str]:
        """The `version` of every release in a Packagist p2 response."""
        response = JsonValue.parse(text, cls.URL).named("the Packagist response")
        packages = response.member("packages", "Packagist packages")
        releases = packages.member("filament/filament", "Packagist releases")
        versions: list[str] = []
        for entry in releases.as_list():
            version = JsonValue(entry, "a Packagist release").as_object().get("version")
            if not isinstance(version, str):
                raise FtkError(f"a Packagist release has no version: {cls.URL}")
            versions.append(version)
        return versions

    def latest_stable(self) -> str:
        """The newest stable 5.x release, as `5.<minor>.<patch>`."""
        stable = [
            (int(match.group(1)), int(match.group(2)))
            for version in self.versions(self._http.get(self.URL))
            if (match := self.STABLE_5_RE.match(version))
        ]
        if not stable:
            raise FtkError("no stable 5.x release found on Packagist")
        minor, patch = max(stable)
        return f"5.{minor}.{patch}"
