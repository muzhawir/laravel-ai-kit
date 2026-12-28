import argparse
import os
import pathlib
from typing import final, override

from ftklib.arguments import Arguments
from ftklib.callout_ignores import CalloutIgnores
from ftklib.command import Command
from ftklib.docs_check import DocsCheck
from ftklib.exclusions import Exclusions
from ftklib.forbid_list import ForbidList
from ftklib.git import Git
from ftklib.host_project import HostProject
from ftklib.http_client import HttpClient
from ftklib.page_cache import PageCache
from ftklib.validator import Validator


@final
class ValidateCommand(Command):
    name = "validate"
    help = "check the skill against the Rule File Contract"

    def __init__(self, http: HttpClient, git: Git) -> None:
        self._http: HttpClient = http
        self._git: Git = git

    @override
    def configure(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument("--skill", required=True)
        parser.add_argument(
            "--forbid",
            default="",
            help="extra comma-separated host-project identifiers",
        )
        parser.add_argument(
            "--forbid-file",
            default="",
            help="identifiers, one per line (default: $FTK_FORBID_FILE, else "
            f"{ForbidList.FILE_NAME} at the host repository root)",
        )
        parser.add_argument(
            "--offline",
            action="store_true",
            help="skip llms.txt coverage, HTTP, and page checks",
        )

    @override
    def run(self, args: Arguments) -> int:
        host = HostProject.find(self._git)
        forbid = ForbidList(args.forbid, args.forbid_file, os.environ, host).words()
        docs = (
            None
            if args.offline
            else DocsCheck(
                self._http,
                PageCache.default(self._http),
                CalloutIgnores.load(),
                Exclusions.load(),
            )
        )
        report = Validator(pathlib.Path(args.skill), forbid, host, docs).run()
        if not forbid:
            report.warn(
                "forbid",
                "no host-project identifiers to check: run `ftk.py init-forbid` to "
                f"create {ForbidList.FILE_NAME}, then review it",
            )
        for line in report.errors + report.warnings:
            print(line)
        print(f"{len(report.errors)} error(s), {len(report.warnings)} warning(s)")
        return 1 if report.errors else 0
