import argparse
from typing import final, override

from ftklib.arguments import Arguments
from ftklib.command import Command
from ftklib.http_client import HttpClient
from ftklib.packagist import Packagist


@final
class LatestCommand(Command):
    name = "latest"
    help = "print the newest stable Filament v5 release"

    def __init__(self, http: HttpClient) -> None:
        self._http: HttpClient = http

    @override
    def configure(self, parser: argparse.ArgumentParser) -> None:
        """No options."""

    @override
    def run(self, args: Arguments) -> int:
        print(Packagist(self._http).latest_stable())
        return 0
