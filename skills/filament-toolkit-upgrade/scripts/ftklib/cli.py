import argparse
import sys
from collections.abc import Sequence

from ftklib.arguments import Arguments
from ftklib.command import Command
from ftklib.commands.diff_command import DiffCommand
from ftklib.commands.fetch_command import FetchCommand
from ftklib.commands.init_forbid_command import InitForbidCommand
from ftklib.commands.installed_command import InstalledCommand
from ftklib.commands.latest_command import LatestCommand
from ftklib.commands.outline_command import OutlineCommand
from ftklib.commands.review_command import ReviewCommand
from ftklib.commands.sync_structure_command import SyncStructureCommand
from ftklib.commands.usage_command import UsageCommand
from ftklib.commands.validate_command import ValidateCommand
from ftklib.ftk_error import FtkError
from ftklib.git import Git
from ftklib.http_client import HttpClient


class Cli:
    """The `ftk.py` command line: parses the arguments, runs the chosen command,
    and turns an FtkError into exit status 2 with a one-line message."""

    def __init__(self, description: str, commands: Sequence[Command]) -> None:
        self._description: str = description
        self._commands: dict[str, Command] = {
            command.name: command for command in commands
        }

    @classmethod
    def default(cls, description: str) -> Cli:
        """Every command, in the order `--help` lists them."""
        http, git = HttpClient(), Git()
        return cls(
            description,
            [
                LatestCommand(http),
                InstalledCommand(git),
                FetchCommand(http),
                OutlineCommand(http),
                ReviewCommand(http),
                UsageCommand(git),
                DiffCommand(git),
                SyncStructureCommand(http),
                ValidateCommand(http, git),
                InitForbidCommand(git),
            ],
        )

    def parser(self) -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(
            prog="ftk.py",
            description=self._description,
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        subparsers = parser.add_subparsers(
            dest="command_name", required=True, metavar="COMMAND"
        )
        for command in self._commands.values():
            command.configure(subparsers.add_parser(command.name, help=command.help))
        return parser

    def main(self, argv: Sequence[str]) -> int:
        args = self.parser().parse_args(argv, namespace=Arguments())
        try:
            return self._commands[args.command_name].run(args)
        except FtkError as error:
            print(f"ftk: error: {error}", file=sys.stderr)
            return 2
        except KeyboardInterrupt:
            return 130
