import pathlib

from ftklib.ftk_error import FtkError
from ftklib.git import Git
from ftklib.json_value import JsonValue


class HostProject:
    """The Laravel project that hosts the skills: its git repository and Composer
    files."""

    def __init__(self, root: pathlib.Path, git: Git) -> None:
        self.root: pathlib.Path = root
        self._git: Git = git

    @classmethod
    def find(cls, git: Git) -> HostProject | None:
        """The project holding the current directory, or None outside a git
        repository."""
        root = git.repo_root()
        return cls(root, git) if root is not None else None

    @classmethod
    def require(cls, git: Git) -> HostProject:
        project = cls.find(git)
        if project is None:
            raise FtkError("run this command inside the host project's git repository")
        return project

    def tracked_files(self, glob: str) -> list[str]:
        """Tracked files matching `glob` that exist in the working tree: a file
        deleted or renamed away but not yet committed stays in the index, and is
        not part of the code as it now stands."""
        return [
            file
            for file in self._git.tracked_files(glob, self.root)
            if (self.root / file).is_file()
        ]

    def read_text(self, file: str) -> str:
        return (self.root / file).read_text(encoding="utf-8", errors="replace")

    def installed_version(self) -> str:
        """The filament/filament version locked in composer.lock, without a leading
        `v`."""
        lock = JsonValue.read(self.root / "composer.lock").named("composer.lock")
        for key in ("packages", "packages-dev"):
            for entry in lock.member(key, f"composer.lock {key}", []).as_list():
                package = JsonValue(entry, f"a composer.lock {key} entry").as_object()
                if package.get("name") != "filament/filament":
                    continue
                version = package.get("version")
                if not isinstance(version, str) or not version:
                    raise FtkError("composer.lock has no version for filament/filament")
                return version.removeprefix("v")
        raise FtkError("filament/filament is not in composer.lock")

    def app_namespace(self) -> str | None:
        """The PSR-4 namespace composer.json maps to `app/`, e.g. `App\\`; None when
        there is none."""
        try:
            composer = JsonValue.read(self.root / "composer.json")
        except FtkError:
            return None
        autoload = composer.named("composer.json").member(
            "autoload", "composer.json autoload", {}
        )
        psr4 = autoload.member("psr-4", "composer.json autoload.psr-4", {})
        for namespace, directories in psr4.as_object().items():
            listed = (
                [directories]
                if isinstance(directories, str)
                else JsonValue(
                    directories, f"composer.json psr-4 {namespace}"
                ).as_list()
            )
            if "app/" in listed:
                return namespace
        return None
