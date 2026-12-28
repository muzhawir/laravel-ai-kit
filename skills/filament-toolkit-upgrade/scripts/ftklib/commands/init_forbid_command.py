import argparse
from typing import final, override

from ftklib.arguments import Arguments
from ftklib.command import Command
from ftklib.forbid_list import ForbidList
from ftklib.ftk_error import FtkError
from ftklib.git import Git
from ftklib.host_project import HostProject


@final
class InitForbidCommand(Command):
    """Create a draft forbid list at the host repository root when there is none;
    an existing list is left unchanged."""

    name = "init-forbid"
    help = (
        f"create a draft {ForbidList.FILE_NAME} at the host repository root when "
        "there is none"
    )

    def __init__(self, git: Git) -> None:
        self._git: Git = git

    @override
    def configure(self, parser: argparse.ArgumentParser) -> None:
        """No options."""

    @override
    def run(self, args: Arguments) -> int:
        host = HostProject.find(self._git)
        if host is None:
            raise FtkError(
                f"not inside a git repository: create {ForbidList.FILE_NAME} by hand "
                "or pass --forbid-file"
            )
        path = host.root / ForbidList.FILE_NAME
        if path.exists():
            print(f"{path} exists; left unchanged")
            return 0
        path.write_text(ForbidList.draft(host), encoding="utf-8")
        print(f"wrote {path}; review it before running validate")
        return 0
