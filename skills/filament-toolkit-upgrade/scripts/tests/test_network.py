import unittest

from ftklib.ftk_error import FtkError
from ftklib.http_client import HttpClient
from tests.fake_response import FakeResponse
from tests.scripted_opener import ScriptedOpener

URL = "https://example.test/"


class NetworkTest(unittest.TestCase):
    def client(self, opener: ScriptedOpener) -> HttpClient:
        return HttpClient(opener=opener, sleep=lambda _seconds: None)

    def test_http_429_is_retried(self) -> None:
        limited = ScriptedOpener.http_error(429, "Too Many Requests")
        opener = ScriptedOpener([limited, FakeResponse(b"ok")])
        self.assertEqual(self.client(opener).get(URL), "ok")

    def test_http_status_retries_429(self) -> None:
        limited = ScriptedOpener.http_error(429, "Too Many Requests")
        opener = ScriptedOpener([limited, FakeResponse(status=200)])
        self.assertEqual(self.client(opener).status(URL), 200)

    def test_http_404_is_not_retried(self) -> None:
        opener = ScriptedOpener([ScriptedOpener.http_error(404, "Not Found")])
        with self.assertRaises(FtkError):
            self.client(opener).get(URL)
        self.assertEqual(opener.calls, 1)
