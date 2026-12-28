import argparse
from abc import ABC, abstractmethod
from typing import ClassVar

from ftklib.arguments import Arguments


class Command(ABC):
    """One `ftk.py` subcommand: its name, its help line, its options, and what it
    does. `run` returns the exit status; it raises FtkError for exit status 2."""

    name: ClassVar[str]
    help: ClassVar[str]

    @abstractmethod
    def configure(self, parser: argparse.ArgumentParser) -> None:
        """Add the command's options."""

    @abstractmethod
    def run(self, args: Arguments) -> int: ...
