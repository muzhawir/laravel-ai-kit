import argparse
import pathlib
from typing import final, override

from ftklib.arguments import Arguments
from ftklib.command import Command
from ftklib.doc_link import DocLink
from ftklib.exclusions import Exclusions
from ftklib.http_client import HttpClient
from ftklib.llms_index import LlmsIndex
from ftklib.rule_sync import RuleSync


@final
class SyncStructureCommand(Command):
    """Add, reorder, and retitle rule file sections to match llms.txt. Every file is
    planned before any is written, so one file that cannot be synced leaves all of
    them unchanged."""

    name = "sync-structure"
    help = "align rule file sections with llms.txt"

    def __init__(self, http: HttpClient) -> None:
        self._http: HttpClient = http

    @override
    def configure(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument("--skill", required=True)
        parser.add_argument(
            "--dry-run", action="store_true", help="print the changes without writing"
        )

    @override
    def run(self, args: Arguments) -> int:
        rules_dir = pathlib.Path(args.skill) / "rules"
        index = LlmsIndex.fetch(self._http)
        grouped: dict[str, list[DocLink]] = {}
        for link in Exclusions.load().covered(index.links):
            grouped.setdefault(link.rule_name, []).append(link)
        planned: list[tuple[pathlib.Path, str, list[str]]] = []
        for name, links in grouped.items():
            path = rules_dir / f"{name}.md"
            sync = RuleSync(path, name, links)
            text = sync.render()
            if not (path.exists() and path.read_text(encoding="utf-8") == text):
                messages = sync.messages or [
                    f"NORMALIZED rules/{name}.md: frontmatter or spacing rewritten; "
                    "every content line kept"
                ]
                planned.append((path, text, messages))
        for path, text, messages in planned:
            for message in messages:
                print(message)
            if not args.dry_run:
                rules_dir.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
        for path in sorted(rules_dir.glob("*.md")):
            if path.stem not in grouped:
                print(
                    f"ORPHANED rules/{path.name}: no llms.txt page belongs to it "
                    "(move its conventions, then delete it)"
                )
        return 0
