from typing import Protocol


class PageSource(Protocol):
    """Where docs pages are read from: the page cache, or a fake in tests."""

    def page(self, url: str, /) -> str: ...
