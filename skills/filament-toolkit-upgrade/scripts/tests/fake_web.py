import urllib.request
from collections.abc import Iterable, Mapping

from ftklib.doc_link import DocLink
from ftklib.http_response import HttpResponse
from tests.fake_response import FakeResponse


class FakeWeb:
    """An `HttpClient` opener serving fixed pages: a GET answers with the page at
    its URL, a HEAD with `status` for every URL."""

    def __init__(self, pages: Mapping[str, str], status: int = 200) -> None:
        self._pages: dict[str, str] = dict(pages)
        self._status: int = status

    @staticmethod
    def llms_text(links: Iterable[DocLink]) -> str:
        """An llms.txt listing `links`."""
        return "".join(f"- [{link.title}]({link.url})\n" for link in links)

    def __call__(
        self, request: urllib.request.Request, timeout: float, /
    ) -> HttpResponse:
        if request.get_method() == "HEAD":
            return FakeResponse(status=self._status)
        return FakeResponse(self._pages[request.full_url].encode())
