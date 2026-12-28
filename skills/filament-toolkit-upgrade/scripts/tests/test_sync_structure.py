import contextlib
import io
import pathlib
import tempfile
import unittest
from collections.abc import Sequence
from typing import ClassVar

from ftklib.arguments import Arguments
from ftklib.commands.sync_structure_command import SyncStructureCommand
from ftklib.doc_link import DocLink
from ftklib.docs_site import DocsSite
from ftklib.ftk_error import FtkError
from ftklib.http_client import HttpClient
from ftklib.rule_sync import RuleSync
from tests.fake_web import FakeWeb
from tests.fixtures import BASE, VALID_RULE


class SyncStructureTest(unittest.TestCase):
    PAGES: ClassVar[list[DocLink]] = [
        DocLink("Overview", f"{BASE}tables/overview.md"),
        DocLink("Text column", f"{BASE}tables/columns/text.md"),
    ]

    def sync(
        self, text: str, pages: Sequence[DocLink] | None = None
    ) -> tuple[str, list[str]]:
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "tables.md"
            path.write_text(text)
            sync = RuleSync(path, "tables", pages or self.PAGES)
            return sync.render(), sync.messages

    def command(self, pages: Sequence[DocLink]) -> SyncStructureCommand:
        web = FakeWeb({DocsSite.LLMS_URL: FakeWeb.llms_text(pages)})
        return SyncStructureCommand(HttpClient(opener=web))

    def test_existing_file_is_stable(self) -> None:
        self.assertEqual(self.sync(VALID_RULE), (VALID_RULE, []))

    def test_added_retitled_and_removed_sections(self) -> None:
        pages = [
            DocLink("Overview (new)", f"{BASE}tables/overview.md"),
            DocLink("Icon", f"{BASE}tables/columns/icon.md"),
        ]
        text, messages = self.sync(VALID_RULE, pages)
        self.assertEqual(
            [message.split()[0] for message in messages],
            ["RETITLED", "ADDED", "REMOVED"],
        )
        self.assertIn("## Overview (new)", text)
        self.assertIn(
            f"## Columns: Icon\n\n> References: {BASE}tables/columns/icon.md\n\nTODO",
            text,
        )
        self.assertIn("### Defer every table", text)

    def test_new_file_skeleton(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            sync = RuleSync(pathlib.Path(directory) / "tables.md", "tables", self.PAGES)
            text = sync.render()
        self.assertEqual(sync.messages[-1], "CREATED  rules/tables.md")
        self.assertTrue(text.endswith("---\n\n## Project Conventions\n\nNone.\n"))

    def test_refuses_a_section_without_a_reference(self) -> None:
        with self.assertRaisesRegex(FtkError, "fix before syncing"):
            self.sync(
                VALID_RULE.replace(f"> References: {BASE}tables/overview.md\n", "")
            )

    def test_refuses_two_sections_citing_one_page(self) -> None:
        duplicated = VALID_RULE.replace(
            f"> References: {BASE}tables/columns/text.md",
            f"> References: {BASE}tables/overview.md",
        )
        with self.assertRaisesRegex(FtkError, "two sections cite"):
            self.sync(duplicated)

    def run_command(
        self, files: dict[str, str], pages: Sequence[DocLink], dry_run: bool
    ) -> tuple[str, pathlib.Path, dict[str, str]]:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        skill = pathlib.Path(directory.name)
        (skill / "rules").mkdir()
        for name, text in files.items():
            (skill / "rules" / name).write_text(text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.command(pages).run(Arguments(skill=str(skill), dry_run=dry_run))
        return (
            out.getvalue(),
            skill,
            {p.name: p.read_text() for p in (skill / "rules").glob("*.md")},
        )

    def test_reports_a_rule_file_no_page_belongs_to(self) -> None:
        gone = VALID_RULE.replace("name: tables", "name: gone")
        output, _, files = self.run_command(
            {"tables.md": VALID_RULE, "gone.md": gone}, self.PAGES, dry_run=False
        )
        self.assertIn("ORPHANED rules/gone.md", output)
        self.assertEqual(files["gone.md"], gone)

    def test_writes_nothing_when_one_file_cannot_be_synced(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        skill = pathlib.Path(directory.name)
        (skill / "rules").mkdir()
        (skill / "rules/tables.md").write_text(VALID_RULE)
        broken = VALID_RULE.replace("name: tables", "name: forms").replace(
            f"> References: {BASE}tables/overview.md\n", ""
        )
        (skill / "rules/forms.md").write_text(broken)
        # tables.md comes first in llms.txt order and would gain a section; forms.md
        # cannot be parsed.
        pages = [
            *self.PAGES,
            DocLink("Icon", f"{BASE}tables/columns/icon.md"),
            DocLink("Overview", f"{BASE}forms/overview.md"),
        ]
        with (
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(FtkError),
        ):
            self.command(pages).run(Arguments(skill=str(skill), dry_run=False))
        self.assertEqual((skill / "rules/tables.md").read_text(), VALID_RULE)
        self.assertEqual((skill / "rules/forms.md").read_text(), broken)

    def test_refuses_text_the_rewrite_would_drop(self) -> None:
        for lossy in [
            VALID_RULE.replace("# Tables\n", "# Tables\n\nIntro paragraph.\n"),
            VALID_RULE.replace("---\n\n# Tables", "---\n\nPreface.\n\n# Tables"),
        ]:
            with self.assertRaisesRegex(FtkError, "would be lost"):
                self.sync(lossy)

    def test_refuses_a_second_h1_and_extra_frontmatter_keys(self) -> None:
        with self.assertRaisesRegex(FtkError, "more than one H1"):
            self.sync(VALID_RULE + "\n# Appendix\n")
        with self.assertRaisesRegex(FtkError, "frontmatter key 'owner'"):
            self.sync(VALID_RULE.replace("references:", "owner: me\nreferences:"))

    def test_reports_a_rewrite_without_structural_change(self) -> None:
        unquoted = VALID_RULE.replace(
            '    - "app/Tables/*.php"', "    - app/Tables/*.php"
        )
        output, _, files = self.run_command(
            {"tables.md": unquoted}, self.PAGES, dry_run=True
        )
        self.assertIn("NORMALIZED rules/tables.md", output)
        self.assertEqual(files["tables.md"], unquoted)

    def test_dry_run_writes_nothing(self) -> None:
        pages = [*self.PAGES, DocLink("Icon", f"{BASE}tables/columns/icon.md")]
        output, _, files = self.run_command(
            {"tables.md": VALID_RULE}, pages, dry_run=True
        )
        self.assertIn("ADDED", output)
        self.assertEqual(files["tables.md"], VALID_RULE)
