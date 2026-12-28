import re
from collections.abc import Sequence
from typing import ClassVar

from ftklib.docs_site import DocsSite
from ftklib.report import Report


class TextCheck:
    """Contract rule 9 on the body of a skill file: no `TODO`, docs links only to
    v5 `.md` pages or the gateway, no GitHub docs links, no host identifier."""

    TODO_RE: ClassVar[re.Pattern[str]] = re.compile(r"\bTODO\b")
    URL_RE: ClassVar[re.Pattern[str]] = re.compile(r"https?://[^\s)>\]`]+")

    def __init__(self, forbid: Sequence[str]) -> None:
        self._forbid: list[str] = list(forbid)

    def check(
        self, where: str, lines: Sequence[str], start: int, report: Report
    ) -> None:
        for index in range(start, len(lines)):
            line = lines[index]
            if self.TODO_RE.search(line):
                report.error(where, "unresolved TODO", index)
            for found in self.URL_RE.finditer(line):
                url = found.group(0)
                if (
                    "filamentphp.com/docs" in url
                    and url not in DocsSite.ALLOWED_LINKS
                    and not DocsSite.is_page_url(url)
                ):
                    report.error(
                        where, f"docs link must be a 5.x .md URL: {url}", index
                    )
                if "github.com/filamentphp" in url:
                    report.error(
                        where, f"GitHub docs links are not allowed: {url}", index
                    )
            lowered = line.lower()
            for word in self._forbid:
                if word.lower() in lowered:
                    report.error(where, f"forbidden project identifier '{word}'", index)
