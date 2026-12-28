import argparse
import pathlib
from typing import final, override

from ftklib.arguments import Arguments
from ftklib.callout_ignores import CalloutIgnores
from ftklib.command import Command
from ftklib.docs_page import DocsPage
from ftklib.ftk_error import FtkError
from ftklib.http_client import HttpClient
from ftklib.page_cache import PageCache
from ftklib.page_outline import PageOutline
from ftklib.rule_doc import RuleDoc


@final
class ReviewCommand(Command):
    """Print each official section's rules above its page outline, to audit them
    side by side."""

    name = "review"
    help = "print each official section's rules above its page outline"

    def __init__(self, http: HttpClient) -> None:
        self._http: HttpClient = http

    @override
    def configure(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument(
            "--skill", required=True, help="the filament-toolkit skill directory"
        )
        parser.add_argument("--rule", required=True, help="rule file name without .md")
        parser.add_argument(
            "--section",
            action="append",
            default=[],
            help="limit to this H2 title (repeatable)",
        )

    @override
    def run(self, args: Arguments) -> int:
        path = pathlib.Path(args.skill) / "rules" / f"{args.rule}.md"
        if not path.is_file():
            raise FtkError(f"{path} not found")
        doc, cache, ignores = (
            RuleDoc.parse(path),
            PageCache.default(self._http),
            CalloutIgnores.load(),
        )
        sections = [
            section
            for section in doc.sections
            if not args.section or section.title in args.section
        ]
        if args.section and not sections:
            raise FtkError(
                f"no section of rules/{path.name} is titled {', '.join(args.section)}"
            )
        for section in sections:
            if section.url is None:
                raise FtkError(
                    f"rules/{path.name}: '## {section.title}' {section.reference_error}"
                )
            print(f"\n## {section.title}  <{section.url}>")
            for line in doc.section_lines(section):
                if line.strip():
                    print(f"  RULE  {line}")
            page = DocsPage(cache.page(section.url))
            for line in PageOutline(page, ignores).lines():
                if not line.startswith("IMPORTS:"):
                    print(f"  PAGE  {line}")
        return 0
