import time
from collections.abc import Callable
from typing import ClassVar, cast

# About 22 ms to import, and only the network commands need them.
lazy import urllib.error
lazy import urllib.request

from ftklib.ftk_error import FtkError
from ftklib.http_response import HttpResponse

type Opener = Callable[[urllib.request.Request, float], HttpResponse]


class HttpClient:
    """GET and HEAD requests that retry rate limits, server errors, and timeouts
    with exponential backoff."""

    RETRY_STATUSES: ClassVar[frozenset[int]] = frozenset({429, 500, 502, 503, 504})
    USER_AGENT: ClassVar[str] = "filament-toolkit-upgrade"

    def __init__(
        self,
        *,
        opener: Opener | None = None,
        sleep: Callable[[float], None] = time.sleep,
        attempts: int = 3,
        timeout: float = 30,
    ) -> None:
        self._opener: Opener = opener or self._urlopen
        self._sleep: Callable[[float], None] = sleep
        self._attempts: int = attempts
        self._timeout: float = timeout

    def get(self, url: str) -> str:
        """`url` as UTF-8 text."""
        request = urllib.request.Request(url, headers={"User-Agent": self.USER_AGENT})
        for attempt in range(1, self._attempts + 1):
            try:
                with self._opener(request, self._timeout) as response:
                    return response.read().decode("utf-8")
            except urllib.error.HTTPError as error:
                if error.code not in self.RETRY_STATUSES or attempt == self._attempts:
                    raise FtkError(f"HTTP {error.code} for {url}") from error
            except (urllib.error.URLError, TimeoutError) as error:
                if attempt == self._attempts:
                    raise FtkError(f"cannot fetch {url}: {error}") from error
            self._backoff(attempt)
        raise AssertionError("unreachable")

    def status(self, url: str) -> int:
        """Status of a HEAD request; 0 when the host cannot be reached."""
        request = urllib.request.Request(
            url, method="HEAD", headers={"User-Agent": self.USER_AGENT}
        )
        status = 0
        for attempt in range(1, self._attempts + 1):
            try:
                with self._opener(request, self._timeout) as response:
                    return response.status
            except urllib.error.HTTPError as error:
                status = error.code
                if status not in self.RETRY_STATUSES:
                    return status
            except urllib.error.URLError, TimeoutError:
                status = 0
            if attempt < self._attempts:
                self._backoff(attempt)
        return status

    def _backoff(self, attempt: int) -> None:
        self._sleep(2.0 ** (attempt - 1))

    @staticmethod
    def _urlopen(request: urllib.request.Request, timeout: float) -> HttpResponse:
        # An https request always answers with an http.client.HTTPResponse; the
        # stubs type the result as Any for every scheme.
        return cast("HttpResponse", urllib.request.urlopen(request, timeout=timeout))
