import contextlib
import io
import pathlib
import subprocess
import tempfile
import unittest
from collections.abc import Mapping
from typing import override

from ftklib.arguments import Arguments
from ftklib.commands.init_forbid_command import InitForbidCommand
from ftklib.forbid_list import ForbidList
from ftklib.ftk_error import FtkError
from ftklib.git import Git
from ftklib.host_project import HostProject
from tests.rooted_git import RootedGit


class ForbidTest(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.directory: tempfile.TemporaryDirectory[str] = tempfile.TemporaryDirectory()
        self.root: pathlib.Path = pathlib.Path(self.directory.name)
        subprocess.run(["git", "init", "--quiet", str(self.root)], check=True)

    @override
    def tearDown(self) -> None:
        self.directory.cleanup()

    def read(
        self,
        words: str = "extra",
        explicit_file: str = "",
        environ: Mapping[str, str] | None = None,
    ) -> list[str]:
        host = HostProject(self.root, Git())
        return ForbidList(words, explicit_file, environ or {}, host).words()

    def test_read_from_the_host_repository_root(self) -> None:
        (self.root / ForbidList.FILE_NAME).write_text(
            "# comment\nAcme\n  # an indented note\n"
        )
        self.assertEqual(self.read(), ["extra", "Acme"])

    def test_file_from_the_environment_wins_over_the_host_dotfile(self) -> None:
        (self.root / ForbidList.FILE_NAME).write_text("Acme\n")
        (self.root / "other.txt").write_text("Globex\n")
        self.assertEqual(
            self.read(environ={"FTK_FORBID_FILE": str(self.root / "other.txt")}),
            ["extra", "Globex"],
        )

    def test_missing_explicit_file_fails(self) -> None:
        with self.assertRaises(FtkError):
            self.read(explicit_file=str(self.root / "missing.txt"))

    def test_host_without_a_list_reads_only_extra_words(self) -> None:
        self.assertEqual(self.read(), ["extra"])

    def init_forbid(self) -> str:
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(
                InitForbidCommand(RootedGit(self.root)).run(Arguments()), 0
            )
        return (self.root / ForbidList.FILE_NAME).read_text()

    def test_init_drafts_the_project_name_and_comments_out_model_names(self) -> None:
        (self.root / "app/Models/Billing").mkdir(parents=True)
        (self.root / "app/Models/User.php").write_text("<?php\n")
        (self.root / "app/Models/Billing/Invoice.php").write_text("<?php\n")
        subprocess.run(["git", "-C", str(self.root), "add", "."], check=True)
        self.assertIn("# Invoice\n# User\n", self.init_forbid())
        words = self.read(words="")
        self.assertEqual(words[0], self.root.name)
        self.assertNotIn("User", words)
        self.assertNotIn("Invoice", words)

    def test_init_leaves_an_existing_list_unchanged(self) -> None:
        (self.root / ForbidList.FILE_NAME).write_text("Acme\n")
        self.assertEqual(self.init_forbid(), "Acme\n")
