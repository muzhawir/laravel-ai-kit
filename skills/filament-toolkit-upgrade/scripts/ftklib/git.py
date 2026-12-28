import pathlib
from typing import cast

# About 7 ms to import, and several commands never run git.
lazy import subprocess

from ftklib.ftk_error import FtkError


class Git:
    """The git command line."""

    def run(self, *args: str, cwd: pathlib.Path | str | None = None) -> str:
        try:
            result = subprocess.run(
                ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
            )
        except FileNotFoundError as error:
            raise FtkError("git is not installed") from error
        except subprocess.CalledProcessError as error:
            # `text=True` makes stderr a str; the stubs type it as Any.
            stderr = cast("str | None", error.stderr) or ""
            raise FtkError(f"git {' '.join(args)} failed: {stderr.strip()}") from error
        return result.stdout

    def repo_root(self) -> pathlib.Path | None:
        """The repository holding the current directory, or None outside one."""
        try:
            return pathlib.Path(self.run("rev-parse", "--show-toplevel").strip())
        except FtkError:
            return None

    def tracked_files(self, glob: str, root: pathlib.Path) -> list[str]:
        return self.run("ls-files", "-z", "--", f":(glob){glob}", cwd=root).split("\0")[
            :-1
        ]
