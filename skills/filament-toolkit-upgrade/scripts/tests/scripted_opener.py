import email.message
import urllib.error
import urllib.request
from collections.abc import Sequence

from ftklib.http_response import HttpResponse
from tests.fake_response import FakeResponse


class ScriptedOpener:
    """An `HttpClient` opener that answers each request with the next scripted
    response, or raises the next scripted error; `calls` counts the requests."""

    def __init__(
        self, answers: Sequence[FakeResponse | urllib.error.HTTPError]
    ) -> None:
        self._answers: list[FakeResponse | urllib.error.HTTPError] = list(answers)
        self.calls: int = 0

    @staticmethod
    def http_error(code: int, reason: str) -> urllib.error.HTTPError:
        return urllib.error.HTTPError("u", code, reason, email.message.Message(), None)

    def __call__(
        self, request: urllib.request.Request, timeout: float, /
    ) -> HttpResponse:
        self.calls += 1
        answer = self._answers.pop(0)
        if isinstance(answer, urllib.error.HTTPError):
            raise answer
        return answer
