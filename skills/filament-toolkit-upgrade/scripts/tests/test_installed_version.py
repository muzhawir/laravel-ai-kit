import json
import pathlib
import tempfile
import unittest

from ftklib.ftk_error import FtkError
from ftklib.git import Git
from ftklib.host_project import HostProject


class InstalledVersionTest(unittest.TestCase):
    def test_reads_composer_lock(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            lock = {
                "packages": [{"name": "filament/filament", "version": "v5.11.2"}],
                "packages-dev": [],
            }
            (root / "composer.lock").write_text(json.dumps(lock))
            self.assertEqual(HostProject(root, Git()).installed_version(), "5.11.2")
            (root / "composer.lock").write_text(json.dumps({"packages": []}))
            with self.assertRaises(FtkError):
                HostProject(root, Git()).installed_version()

    def test_a_locked_package_without_a_version_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            lock = {"packages": [{"name": "filament/filament"}]}
            (root / "composer.lock").write_text(json.dumps(lock))
            with self.assertRaisesRegex(FtkError, "no version"):
                HostProject(root, Git()).installed_version()
