import pathlib
import tempfile
import unittest

from ftklib.git import Git
from ftklib.host_project import HostProject


class TrackedFilesTest(unittest.TestCase):
    def test_skips_a_tracked_file_deleted_from_the_working_tree(self) -> None:
        # A rename not yet committed leaves the old path in the index; reading it
        # would crash `usage`.
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            git = Git()
            _ = git.run("init", "--quiet", cwd=root)
            (root / "Kept.php").write_text("<?php\n")
            (root / "Renamed.php").write_text("<?php\n")
            _ = git.run("add", "Kept.php", "Renamed.php", cwd=root)
            (root / "Renamed.php").unlink()

            files = HostProject(root, git).tracked_files("*.php")

            self.assertEqual(files, ["Kept.php"])
