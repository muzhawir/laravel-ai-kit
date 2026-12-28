import argparse
import pathlib
import re
from collections.abc import Iterable, Mapping
from typing import ClassVar, final, override

from ftklib.arguments import Arguments
from ftklib.code_tokens import CodeTokens
from ftklib.command import Command
from ftklib.ftk_error import FtkError
from ftklib.git import Git
from ftklib.host_project import HostProject
from ftklib.official_mentions import OfficialMentions
from ftklib.rule_doc import RuleDoc


@final
class UsageCommand(Command):
    """Measure how the host files a rule file's `paths` match use each call,
    override, property, trait, and parent, next to the official section that
    mentions it."""

    name = "usage"
    help = "measure how the host project uses each call in a rule file's paths"

    HELPERS_GROUP: ClassVar[str] = "imported helper classes"
    # Imported `<namespace>Filament\...` classes with these suffixes are Filament
    # artefacts a glob already covers, not helpers.
    ARTEFACT_SUFFIXES: ClassVar[tuple[str, ...]] = (
        "Resource",
        "Importer",
        "Exporter",
        "RelationManager",
        "Table",
        "Form",
        "Infolist",
        "Page",
        "Widget",
    )
    # A token is listed only when at least this many files of one glob use it: one
    # file is a one-off, not a convention.
    MIN_TOKEN_FILES: ClassVar[int] = 2

    def __init__(self, git: Git) -> None:
        self._git: Git = git

    @override
    def configure(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument(
            "--skill", required=True, help="the filament-toolkit skill directory"
        )
        parser.add_argument("--rule", required=True, help="rule file name without .md")
        parser.add_argument(
            "--only", default="", help="keep only files whose text matches this regex"
        )
        parser.add_argument(
            "--min-share",
            type=float,
            default=0.5,
            help="list a token used by at least this share of one glob's files "
            "(default 0.5)",
        )

    @override
    def run(self, args: Arguments) -> int:
        skill, host = pathlib.Path(args.skill), HostProject.require(self._git)
        rule_path = skill / "rules" / f"{args.rule}.md"
        if not rule_path.is_file():
            raise FtkError(f"{rule_path} not found")
        only = re.compile(args.only) if args.only else None
        texts: dict[str, str] = {}
        groups: dict[str, list[str]] = {}
        for glob in RuleDoc.parse(rule_path).paths:
            files: list[str] = []
            for file in host.tracked_files(glob):
                text = texts.setdefault(file, host.read_text(file))
                if only is None or only.search(text):
                    files.append(file)
            groups[glob] = files
        globs = list(groups)
        scanned = {file for files in groups.values() for file in files}
        namespace = host.app_namespace()
        helpers = (
            sorted(
                self._helper_classes((texts[f] for f in scanned), host, namespace)
                - scanned
            )
            if namespace
            else []
        )
        for file in helpers:
            texts.setdefault(file, host.read_text(file))
        groups[self.HELPERS_GROUP] = helpers
        self._print_rows(args, groups, globs, self._counts(groups, texts))
        if namespace is None:
            print(
                "IMPORTED HELPER CLASSES: not scanned (composer.json maps no PSR-4 "
                "namespace to app/)"
            )
        else:
            print("IMPORTED HELPER CLASSES: " + ", ".join(helpers))
        return 0

    @staticmethod
    def _counts(
        groups: Mapping[str, list[str]], texts: Mapping[str, str]
    ) -> dict[str, dict[str, int]]:
        """Token -> group -> how many of the group's files use it."""
        counts: dict[str, dict[str, int]] = {}
        for group, files in groups.items():
            for file in files:
                for token in CodeTokens.scan(texts[file]):
                    per_group = counts.setdefault(token, {})
                    per_group[group] = per_group.get(group, 0) + 1
        return counts

    def _print_rows(
        self,
        args: Arguments,
        groups: Mapping[str, list[str]],
        globs: list[str],
        counts: Mapping[str, dict[str, int]],
    ) -> None:
        def frequent(per_group: dict[str, int]) -> bool:
            return any(
                per_group.get(glob, 0) >= self.MIN_TOKEN_FILES
                and per_group.get(glob, 0) >= args.min_share * len(groups[glob])
                for glob in globs
            )

        mentioned = OfficialMentions(pathlib.Path(args.skill), args.rule).by_method()
        print(
            "TOKEN\t"
            + "\t".join(f"{group} (M={len(files)})" for group, files in groups.items())
            + "\tOFFICIAL SECTION"
        )
        rows = sorted(
            (
                (sum(per.values()), token, per)
                for token, per in counts.items()
                if frequent(per)
            ),
            key=lambda row: (-row[0], row[1]),
        )
        for _, token, per_group in rows:
            match = re.search(r"(\w+)\(", token)
            name = match.group(1) if match else token.split()[-1]
            cells = "\t".join(
                f"{per_group.get(group, 0)}/{len(files)}"
                for group, files in groups.items()
            )
            print(f"{token}\t{cells}\t{mentioned.get(name, '-')}")

    def _helper_classes(
        self, texts: Iterable[str], host: HostProject, namespace: str
    ) -> set[str]:
        """Files of the `<namespace>Filament\\...` classes the texts import that are
        not Filament artefacts."""
        found: set[str] = set()
        prefix = re.escape(namespace + "Filament\\")
        for text in texts:
            for imported in re.finditer(
                rf"^use ({prefix}[\w\\]+);", text, re.MULTILINE
            ):
                name = imported.group(1)
                if not name.endswith(self.ARTEFACT_SUFFIXES):
                    relative = name.removeprefix(namespace).split("\\")
                    candidate = pathlib.Path("app", *relative).with_suffix(".php")
                    if (host.root / candidate).is_file():
                        found.add(candidate.as_posix())
        return found
