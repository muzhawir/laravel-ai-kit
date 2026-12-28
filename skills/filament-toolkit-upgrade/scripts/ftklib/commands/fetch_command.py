import argparse
import sys
from typing import final, override

from ftklib.arguments import Arguments
from ftklib.command import Command
from ftklib.docs_page import DocsPage
from ftklib.http_client import HttpClient
from ftklib.page_cache import PageCache


@final
class FetchCommand(Command):
    """Print the page even when its format is not recognised (it is what you read to
    fix ftk.py), warning on stderr."""

    name = "fetch"
    help = "print a docs page as the other commands read it"

    def __init__(self, http: HttpClient) -> None:
        self._http: HttpClient = http

    @override
    def configure(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument("url")

    @override
    def run(self, args: Arguments) -> int:
        text = PageCache.default(self._http).page(args.url)
        for problem in DocsPage(text).format_problems():
            print(
                f"ftk: warning: docs format not recognised, update ftk.py: {problem}",
                file=sys.stderr,
            )
        sys.stdout.write(text)
        return 0
