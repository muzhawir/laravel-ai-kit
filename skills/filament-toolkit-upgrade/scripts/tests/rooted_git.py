import pathlib
from typing import override

from ftklib.git import Git


class RootedGit(Git):
    """Git that reports `root` as the current repository, wherever the tests run."""

    def __init__(self, root: pathlib.Path) -> None:
        self._root: pathlib.Path = root

    @override
    def repo_root(self) -> pathlib.Path | None:
        return self._root
