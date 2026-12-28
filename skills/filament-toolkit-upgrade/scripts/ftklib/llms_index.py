import re
from dataclasses import dataclass
from typing import ClassVar

from ftklib.doc_link import DocLink
from ftklib.docs_site import DocsSite
from ftklib.ftk_error import FtkError
from ftklib.http_client import HttpClient


@dataclass(frozen=True)
class LlmsIndex:
    """The v5 pages llms.txt lists, in its order."""

    LINK_RE: ClassVar[re.Pattern[str]] = re.compile(
        r"\[([^\]]*)\]\((" + re.escape(DocsSite.BASE) + r"[^)\s]+\.md)\)"
    )

    links: tuple[DocLink, ...]

    @classmethod
    def parse(cls, text: str) -> LlmsIndex:
        return cls(
            tuple(
                DocLink(link.group(1).strip(), link.group(2))
                for link in cls.LINK_RE.finditer(text)
            )
        )

    @classmethod
    def fetch(cls, http: HttpClient) -> LlmsIndex:
        index = cls.parse(http.get(DocsSite.LLMS_URL))
        if not index.links:
            raise FtkError(
                f"no {DocsSite.BASE} pages found in {DocsSite.LLMS_URL}: "
                "its format may have changed"
            )
        return index

    def by_url(self) -> dict[str, DocLink]:
        return {link.url: link for link in self.links}
