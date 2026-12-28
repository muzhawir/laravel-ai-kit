from types import TracebackType
from typing import Self


class FakeResponse:
    """An `HttpResponse` with a fixed body and status."""

    def __init__(self, body: bytes = b"", status: int = 200) -> None:
        self._body: bytes = body
        self._status: int = status

    @property
    def status(self) -> int:
        return self._status

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
        /,
    ) -> None:
        return None
