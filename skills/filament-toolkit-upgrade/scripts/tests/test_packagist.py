import contextlib
import io
import json
import unittest

from ftklib.arguments import Arguments
from ftklib.commands.latest_command import LatestCommand
from ftklib.ftk_error import FtkError
from ftklib.http_client import HttpClient
from ftklib.packagist import Packagist
from tests.fake_web import FakeWeb


class PackagistTest(unittest.TestCase):
    def response(self, *releases: object) -> str:
        return json.dumps({"packages": {"filament/filament": list(releases)}})

    def test_latest_prints_the_highest_stable_5x_release(self) -> None:
        text = self.response(
            {"version": "v5.9.10"},
            {"version": "v5.11.2"},
            {"version": "v5.12.0-beta1"},
            {"version": "v4.20.0"},
        )
        command = LatestCommand(HttpClient(opener=FakeWeb({Packagist.URL: text})))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(command.run(Arguments()), 0)
        self.assertEqual(out.getvalue(), "5.11.2\n")

    def test_a_release_without_a_version_fails(self) -> None:
        with self.assertRaisesRegex(FtkError, "has no version"):
            Packagist.versions(self.response({"version": "v5.1.0"}, {}))

    def test_an_unexpected_shape_fails(self) -> None:
        with self.assertRaisesRegex(FtkError, "Packagist releases"):
            Packagist.versions(json.dumps({"packages": {}}))
