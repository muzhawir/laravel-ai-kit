import re
from collections.abc import Mapping
from types import MappingProxyType
from typing import ClassVar, final


@final
class DocsSite:
    """The Filament v5 documentation site: its URLs, and the rule file each page
    belongs to."""

    BASE: ClassVar[str] = "https://filamentphp.com/docs/5.x/"
    LLMS_URL: ClassVar[str] = "https://filamentphp.com/docs/llms.txt"
    PAGE_URL_RE: ClassVar[re.Pattern[str]] = re.compile(
        r"^https://filamentphp\.com/docs/5\.x/[a-z0-9/-]+\.md$"
    )
    # Non-page docs links a skill file may mention: the gateway and the v5 path
    # pattern.
    ALLOWED_LINKS: ClassVar[frozenset[str]] = frozenset(
        {LLMS_URL, BASE + "*", BASE + "*.md"}
    )
    # llms.txt groups whose pages belong to a rule file named differently.
    FILE_OVERRIDES: ClassVar[Mapping[str, str]] = MappingProxyType(
        {"panel-configuration": "navigation"}
    )
    # Path segments of a page whose H2 title carries its subgroup
    # (`tables/columns/text.md` -> `Columns: Text column`).
    SUBGROUP_DEPTH: ClassVar[int] = 3

    @classmethod
    def relative(cls, url: str) -> str:
        return url.removeprefix(cls.BASE)

    @classmethod
    def is_page_url(cls, url: str) -> bool:
        return bool(cls.PAGE_URL_RE.match(url))

    @classmethod
    def rule_name(cls, url: str) -> str:
        """The rule file (without `.md`) that covers the page at `url`."""
        group = cls.relative(url).split("/")[0].removesuffix(".md")
        return cls.FILE_OVERRIDES.get(group, group)

    @classmethod
    def url_for_repo_path(cls, path: str) -> str | None:
        """`packages/tables/docs/02-columns/01-overview.md` ->
        `.../5.x/tables/columns/overview.md`; None for a file outside the docs."""
        if match := re.match(r"^packages/([^/]+)/docs/(.+\.md)$", path):
            prefix, rest = match.group(1) + "/", match.group(2)
        elif match := re.match(r"^docs/(.+\.md)$", path):
            prefix, rest = "", match.group(1)
        else:
            return None
        return (
            cls.BASE
            + prefix
            + "/".join(re.sub(r"^\d+-", "", part) for part in rest.split("/"))
        )
