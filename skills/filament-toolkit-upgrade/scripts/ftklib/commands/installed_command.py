import argparse
from typing import final, override

from ftklib.arguments import Arguments
from ftklib.command import Command
from ftklib.git import Git
from ftklib.host_project import HostProject


@final
class InstalledCommand(Command):
    name = "installed"
    help = "print the filament/filament version in composer.lock"

    def __init__(self, git: Git) -> None:
        self._git: Git = git

    @override
    def configure(self, parser: argparse.ArgumentParser) -> None:
        """No options."""

    @override
    def run(self, args: Arguments) -> int:
        print(HostProject.require(self._git).installed_version())
        return 0
