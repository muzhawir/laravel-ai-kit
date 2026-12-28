from types import TracebackType
from typing import Protocol, Self


class HttpResponse(Protocol):
    """The part of an HTTP response `HttpClient` reads; `urlopen` returns one for
    every https request."""

    @property
    def status(self) -> int: ...

    def read(self) -> bytes: ...

    def __enter__(self) -> Self: ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
        /,
    ) -> None: ...
