import pathlib
import unittest

from ftklib.callout_ignores import CalloutIgnores
from ftklib.doc_link import DocLink
from ftklib.docs_check import DocsCheck
from ftklib.docs_site import DocsSite
from ftklib.exclusions import Exclusions
from ftklib.http_client import HttpClient
from ftklib.report import Report
from ftklib.rule_doc import RuleDoc
from tests.fake_page_source import FakePageSource
from tests.fake_web import FakeWeb
from tests.fixtures import BASE, PAGE, VALID_RULE

PAGES = [
    DocLink("Overview", f"{BASE}tables/overview.md"),
    DocLink("Text column", f"{BASE}tables/columns/text.md"),
]


class PageCheckTest(unittest.TestCase):
    """Validator checks of one official section against its docs page."""

    def docs_check(self, page: str, exclusions: tuple[str, ...] = ()) -> DocsCheck:
        web = FakeWeb({DocsSite.LLMS_URL: FakeWeb.llms_text(PAGES)}, status=200)
        return DocsCheck(
            HttpClient(opener=web),
            FakePageSource(page),
            CalloutIgnores(()),
            Exclusions(exclusions),
        )

    def page_errors(self, rule: str, page: str) -> tuple[list[str], int]:
        doc = RuleDoc.parse(pathlib.Path("tables.md"), rule)
        report = Report()
        seen = self.docs_check(page).check_section(
            doc, f"{BASE}tables/overview.md", report
        )
        return report.errors, seen

    def rule(self, bullets: str) -> str:
        return VALID_RULE.replace("- Call `->deferLoading()` on slow tables.", bullets)

    def test_padded_inline_code_counts_as_a_mention(self) -> None:
        errors, _ = self.page_errors(
            VALID_RULE, "## A\n\nUse the ` deferLoading ` method.\n"
        )
        self.assertEqual(errors, [])

    def test_method_mention_needs_a_word_boundary(self) -> None:
        errors, _ = self.page_errors(
            self.rule("- Call `->label()`."),
            "## A\n\nCall ` relabel() ` to rename it.\n",
        )
        self.assertTrue(any("->label()" in error for error in errors), errors)

    def test_each_required_callout_needs_a_bullet(self) -> None:
        errors, seen = self.page_errors(
            self.rule("- Call `->authorize()` on each record."), PAGE
        )
        self.assertEqual(seen, 3)
        self.assertTrue(
            any("2 IMPORTANT/WARNING/CAUTION callout(s)" in error for error in errors),
            errors,
        )

    def test_callout_naming_a_method_needs_a_bullet_naming_it(self) -> None:
        errors, _ = self.page_errors(
            self.rule(
                "- Expect imports to skip policies.\n- Expect opt-in protection."
            ),
            PAGE,
        )
        self.assertTrue(
            any("CAUTION about authorize()" in error for error in errors), errors
        )
        errors, _ = self.page_errors(
            self.rule(
                "- Call `->authorize()` per record.\n- Expect opt-in protection."
            ),
            PAGE,
        )
        self.assertFalse(any("CAUTION about" in error for error in errors), errors)

    def test_class_mention_needs_a_word_boundary(self) -> None:
        rule = self.rule("- Import `Filament\\Tables\\Table`.")
        self.assertEqual(
            self.page_errors(rule, "## A\n\nUse `Table::make()`.\n")[0], []
        )
        errors, _ = self.page_errors(rule, "## A\n\nUse `TableWidget`.\n")
        self.assertTrue(
            any("Filament\\Tables\\Table does not appear" in error for error in errors),
            errors,
        )

    def test_unrecognised_page_format_is_an_error(self) -> None:
        errors, _ = self.page_errors(
            VALID_RULE, "## A\n\n<Warning>\nCall `->deferLoading()`.\n</Warning>\n"
        )
        self.assertTrue(any("update ftk.py" in error for error in errors), errors)

    def test_no_callout_on_any_page_fails_the_run(self) -> None:
        doc = RuleDoc.parse(pathlib.Path("tables.md"), VALID_RULE)
        report = Report()
        self.docs_check("## A\n\nText.\n").check({"tables": doc}, report)
        self.assertTrue(
            any(
                "no callout found on any of 2 pages" in error for error in report.errors
            )
        )

    def test_reference_to_an_excluded_page_is_an_error(self) -> None:
        doc = RuleDoc.parse(pathlib.Path("tables.md"), VALID_RULE)
        report = Report()
        self.docs_check(PAGE, ("tables/columns/",)).check({"tables": doc}, report)
        self.assertTrue(
            any(
                "excluded by config/exclusions.txt" in error for error in report.errors
            ),
            report.errors,
        )
