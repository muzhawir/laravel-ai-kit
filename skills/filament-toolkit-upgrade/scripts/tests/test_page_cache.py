import hashlib
import os
import pathlib
import tempfile
import unittest
from unittest import mock

from ftklib.callout_ignores import CalloutIgnores
from ftklib.docs_page import DocsPage
from ftklib.ftk_error import FtkError
from ftklib.http_client import HttpClient
from ftklib.page_cache import PageCache
from ftklib.page_outline import PageOutline
from tests.fake_web import FakeWeb
from tests.fixtures import BASE

URL = f"{BASE}tables/overview.md"


class PageCacheTest(unittest.TestCase):
    def fetch(self, page: str) -> str:
        with tempfile.TemporaryDirectory() as directory:
            http = HttpClient(opener=FakeWeb({URL: page}))
            return PageCache(pathlib.Path(directory), http).page(URL)

    def test_fetch_keeps_the_intro_before_the_first_h2(self) -> None:
        text = self.fetch(
            "# Title\n\nIntro: a column must be unique.\n\n## A\n\nText.\n"
        )
        self.assertIn("Intro: a column must be unique.", text)

    def test_fetch_keeps_line_numbers_and_unpads_only_outside_fences(self) -> None:
        text = self.fetch(
            "# T\n\nUse ` x() `.\n\n"
            "```php\n$a = ` b `;\n```\n"
            "> ```js\n> s = ` c `;\n> ```\n"
        )
        self.assertEqual(
            text.split("\n"),
            [
                "# T",
                "",
                "Use `x()`.",
                "",
                "```php",
                "$a = ` b `;",
                "```",
                "> ```js",
                "> s = ` c `;",
                "> ```",
                "",
            ],
        )

    def test_line_numbers_count_only_newlines(self) -> None:
        page = "## A\nText\u2028still line two.\n\x0cstill line three must hold.\n"
        self.assertEqual(DocsPage.from_published(page).text, page)
        self.assertIn(
            "3: still line three must hold.",
            PageOutline(DocsPage(page), CalloutIgnores.load()).lines(),
        )

    def test_shared_cache_folder_of_another_user_is_refused(self) -> None:
        with (
            tempfile.TemporaryDirectory() as directory,
            mock.patch.dict(os.environ, {}, clear=True),
            mock.patch.object(tempfile, "gettempdir", return_value=directory),
        ):
            base = PageCache.default_base()
            self.assertEqual(base.stat().st_mode & 0o777, 0o700)
            base.chmod(0o777)
            with self.assertRaises(FtkError):
                PageCache.default_base()

    def test_cache_written_by_another_page_format_is_not_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            legacy = hashlib.sha256(URL.encode()).hexdigest()[:32]
            (root / f"{legacy}.md").write_text("## stale\n")
            http = HttpClient(opener=FakeWeb({URL: "# Fresh\n"}))
            self.assertEqual(PageCache(root, http).page(URL), "# Fresh\n")
