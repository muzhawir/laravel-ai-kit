import unittest

from ftklib.callout_ignores import CalloutIgnores
from ftklib.docs_page import DocsPage
from ftklib.ftk_error import FtkError
from ftklib.page_outline import PageOutline
from tests.fixtures import PAGE


class OutlineTest(unittest.TestCase):
    def outline(self, page: DocsPage | str) -> list[str]:
        docs_page = page if isinstance(page, DocsPage) else DocsPage(page)
        return PageOutline(docs_page, CalloutIgnores.load()).lines()

    def test_security_sections_print_every_prose_line(self) -> None:
        lines = self.outline(
            "## Intro\nPlain sentence.\n"
            "## Security\n### Authorization\nPlain sentence.\n"
            "### Other\nPlain.\n"
            "## Next\nPlain sentence.\n"
        )
        self.assertIn("5: Plain sentence.", lines)
        self.assertIn("7: Plain.", lines)
        self.assertNotIn("2: Plain sentence.", lines)
        self.assertNotIn("9: Plain sentence.", lines)

    def test_security_scope_ends_at_a_sibling_heading(self) -> None:
        page = "## Actions\n### Authorization\nPlain.\n### Styling\nPlain.\n"
        self.assertEqual(
            [line for line in self.outline(page) if "Plain" in line], ["3: Plain."]
        )

    def test_outline_lists_callouts_imports_and_the_required_count(self) -> None:
        lines = self.outline(DocsPage.from_published(PAGE))
        self.assertIn(
            "19: [CAUTION] Importing does not automatically check model policies. "
            "Call `authorize()` on each record.",
            lines,
        )
        self.assertIn("IMPORTS: Filament\\Actions\\ImportAction x1", lines)
        self.assertEqual(lines[-1], "CALLOUTS REQUIRING A BULLET: 2")
        self.assertFalse(any("Source:" in line for line in lines))

    def test_info_block_is_listed_without_requiring_a_bullet(self) -> None:
        lines = self.outline("## A\n\n> **Info**\n>\n> Good to know.\n")
        self.assertIn("3: [INFO] Good to know.", lines)
        self.assertEqual(lines[-1], "CALLOUTS REQUIRING A BULLET: 0")

    def test_plain_quotes_after_the_first_h2_are_printed(self) -> None:
        lines = self.outline(
            "# T\n\n> Filament 5.x documentation\n> Source: x\n\n"
            "## A\n\n> The first column may not use summarizers.\n"
        )
        self.assertIn("8: > The first column may not use summarizers.", lines)
        self.assertFalse(
            any("Source:" in line or "documentation" in line for line in lines)
        )

    def test_plain_quotes_under_a_security_heading_are_printed(self) -> None:
        self.assertIn(
            "3: > Scope the query yourself.",
            self.outline("## A\n### Authorization\n> Scope the query yourself.\n"),
        )

    def test_outline_refuses_an_unrecognised_format(self) -> None:
        with self.assertRaises(FtkError):
            self.outline("## A\n<Warning>\nOld.\n</Warning>\n")
