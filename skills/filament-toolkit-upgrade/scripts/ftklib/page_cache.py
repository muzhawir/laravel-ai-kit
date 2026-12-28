import datetime
import hashlib
import os
import pathlib
import tempfile
from typing import ClassVar

from ftklib.docs_page import DocsPage
from ftklib.ftk_error import FtkError
from ftklib.http_client import HttpClient


class PageCache:
    """Docs pages as `DocsPage.from_published` returns them, stored per local day,
    so repeated runs on the same day stay offline-fast."""

    # Bump when the stored form of a page changes, so a cache written by an older
    # version is never read.
    FORMAT: ClassVar[str] = "2"

    def __init__(self, root: pathlib.Path, http: HttpClient) -> None:
        self.root: pathlib.Path = root
        self._http: HttpClient = http

    @classmethod
    def default(cls, http: HttpClient) -> PageCache:
        today = datetime.datetime.now().astimezone().date().isoformat()
        return cls(cls.default_base() / today, http)

    @staticmethod
    def default_base() -> pathlib.Path:
        """`$FTK_CACHE_DIR`, else a per-user folder in the system temp directory
        that only this user can write."""
        if explicit := os.environ.get("FTK_CACHE_DIR"):
            return pathlib.Path(explicit)
        uid = os.getuid() if hasattr(os, "getuid") else None
        base = (
            pathlib.Path(tempfile.gettempdir())
            / f"filament-toolkit-cache-{uid if uid is not None else 'user'}"
        )
        base.mkdir(mode=0o700, exist_ok=True)
        info = base.stat()
        if uid is not None and (info.st_uid != uid or info.st_mode & 0o022):
            raise FtkError(
                f"{base} is owned by another user or writable by others; "
                "set FTK_CACHE_DIR to a private folder"
            )
        return base

    def page(self, url: str, /) -> str:
        key = hashlib.sha256(f"{self.FORMAT}:{url}".encode()).hexdigest()[:32]
        path = self.root / f"{key}.md"
        if path.exists():
            return path.read_text(encoding="utf-8")
        text = DocsPage.from_published(self._http.get(url)).text
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        partial = path.with_suffix(f".{os.getpid()}.tmp")
        partial.write_text(text, encoding="utf-8")
        partial.replace(path)
        return text
