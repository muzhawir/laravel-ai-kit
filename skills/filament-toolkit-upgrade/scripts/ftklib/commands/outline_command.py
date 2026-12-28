import argparse
from typing import final, override

from ftklib.arguments import Arguments
from ftklib.callout_ignores import CalloutIgnores
from ftklib.command import Command
from ftklib.docs_page import DocsPage
from ftklib.http_client import HttpClient
from ftklib.page_cache import PageCache
from ftklib.page_outline import PageOutline


@final
class OutlineCommand(Command):
    name = "outline"
    help = "print a docs page's headings, callouts, and rule-like sentences"

    def __init__(self, http: HttpClient) -> None:
        self._http: HttpClient = http

    @override
    def configure(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument("url")

    @override
    def run(self, args: Arguments) -> int:
        page = DocsPage(PageCache.default(self._http).page(args.url))
        print("\n".join(PageOutline(page, CalloutIgnores.load()).lines()))
        return 0
