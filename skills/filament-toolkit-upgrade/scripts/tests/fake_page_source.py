class FakePageSource:
    """A `PageSource` that serves one page for every URL."""

    def __init__(self, page: str) -> None:
        self._page: str = page

    def page(self, _url: str, /) -> str:
        return self._page
