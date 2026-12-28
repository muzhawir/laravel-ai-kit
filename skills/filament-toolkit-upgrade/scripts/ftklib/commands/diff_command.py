import argparse
import pathlib
from typing import final, override

from ftklib.arguments import Arguments
from ftklib.command import Command
from ftklib.docs_site import DocsSite
from ftklib.exclusions import Exclusions
from ftklib.git import Git
from ftklib.rule_doc import RuleDoc


@final
class DiffCommand(Command):
    """Map the docs files changed between two Filament git tags to the rule file
    that covers each page."""

    name = "diff"
    help = "map docs files changed between two tags to rule files"

    def __init__(self, git: Git) -> None:
        self._git: Git = git

    @override
    def configure(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument(
            "--repo",
            required=True,
            help="a clone of filamentphp/filament holding both tags",
        )
        parser.add_argument("--from", dest="from_tag", required=True)
        parser.add_argument("--to", dest="to_tag", required=True)
        parser.add_argument("--skill", required=True)

    @override
    def run(self, args: Arguments) -> int:
        output = self._git.run(
            "-C",
            args.repo,
            "diff",
            "--name-status",
            "-M",
            args.from_tag,
            args.to_tag,
            "--",
            "docs",
            ":(glob)packages/*/docs/**",
        )
        owners = {
            url: f"rules/{path.name}"
            for path in sorted((pathlib.Path(args.skill) / "rules").glob("*.md"))
            for url in RuleDoc.parse(path).references
        }
        exclusions = Exclusions.load()
        print("STATUS\tURL\tTARGET\tREPO_PATH")
        for line in output.splitlines():
            status, *paths = line.split("\t")
            for repo_path in paths:
                url = DocsSite.url_for_repo_path(repo_path)
                if url is None:
                    continue
                target = (
                    "EXCLUDED"
                    if exclusions.excludes(url)
                    else owners.get(
                        url, f"UNMAPPED -> rules/{DocsSite.rule_name(url)}.md"
                    )
                )
                print(f"{status[0]}\t{url}\t{target}\t{repo_path}")
        return 0
