import pathlib
import tempfile
import unittest

from ftklib.callout_ignores import CalloutIgnores
from ftklib.docs_page import DocsPage
from tests.fixtures import PAGE

NO_IGNORES = CalloutIgnores(())


class CalloutTest(unittest.TestCase):
    def test_github_alerts_with_line_spans_and_methods(self) -> None:
        found = DocsPage(PAGE).callouts()
        self.assertEqual(
            [(c.kind, c.line, c.end_line) for c in found],
            [("NOTE", 14, 15), ("CAUTION", 19, 21), ("WARNING", 25, 26)],
        )
        self.assertEqual(found[1].methods, frozenset({"authorize"}))
        self.assertEqual(
            found[1].text,
            "Importing does not automatically check model policies. "
            "Call `authorize()` on each record.",
        )

    def test_required_callouts_are_important_warning_and_caution(self) -> None:
        page = (
            "> [!IMPORTANT]\n> Read it.\n\n"
            "> [!TIP]\n> A tip.\n\n"
            "> [!CAUTION]\n> Careful.\n"
        )
        self.assertEqual(
            [c.kind for c in DocsPage(page).required_callouts(NO_IGNORES)],
            ["IMPORTANT", "CAUTION"],
        )
        self.assertEqual(
            [c.kind for c in DocsPage(PAGE).required_callouts(NO_IGNORES)],
            ["CAUTION", "WARNING"],
        )

    def test_alerts_inside_fenced_code_are_ignored(self) -> None:
        page = "```md\n> [!WARNING]\n> Example.\n```\n"
        self.assertEqual(DocsPage(page).callouts(), [])

    def test_adjacent_alerts_are_separate(self) -> None:
        page = "> [!WARNING]\n> One.\n> [!CAUTION]\n> Two.\n"
        self.assertEqual(
            [(c.kind, c.text) for c in DocsPage(page).callouts()],
            [("WARNING", "One."), ("CAUTION", "Two.")],
        )

    def test_callout_ignores_file_is_loaded(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "ignores.txt"
            path.write_text("# comment\n  # indented comment\nDummyJSON\n")
            ignores = CalloutIgnores.load(path)
        self.assertEqual(
            [pattern.pattern for pattern in ignores.patterns], ["DummyJSON"]
        )
        page = (
            "> [!WARNING]\n> DummyJSON will not store it.\n\n"
            "> [!CAUTION]\n> Call `->disabled()`.\n"
        )
        self.assertEqual(
            [c.kind for c in DocsPage(page).required_callouts(ignores)], ["CAUTION"]
        )

    def test_alert_paragraphs_and_lazy_continuation_belong_to_the_alert(self) -> None:
        page = (
            "> [!WARNING]\n> Never call\n`->foo()` in a loop.\n"
            ">\n> Second paragraph.\n\nAfter.\n"
        )
        [callout] = DocsPage(page).callouts()
        self.assertEqual((callout.line, callout.end_line), (1, 5))
        self.assertEqual(
            callout.text, "Never call `->foo()` in a loop. Second paragraph."
        )
        self.assertEqual(callout.methods, frozenset({"foo"}))

    def test_alert_ends_at_a_list_item_after_a_bare_quote_line(self) -> None:
        [callout] = DocsPage("> [!CAUTION]\n> Careful.\n- A list item.\n").callouts()
        self.assertEqual(callout.end_line, 2)

    def test_nested_alerts_are_read(self) -> None:
        self.assertEqual(
            [c.kind for c in DocsPage("> > [!WARNING]\n> > Nested.\n").callouts()],
            ["WARNING"],
        )

    def test_static_calls_in_code_spans_are_methods(self) -> None:
        [callout] = DocsPage(
            "> [!CAUTION]\n"
            "> Pass it through `Str::sanitizeUrl()` or `Foo\\Bar::baz()`.\n"
        ).callouts()
        self.assertEqual(callout.methods, frozenset({"sanitizeUrl", "baz"}))

    def test_info_blockquote_is_an_info_callout(self) -> None:
        page = (
            "> **Info**\n"
            ">\n"
            "> The fallback runs one query per summary; call `->foo()`.\n"
            "\n"
            "After.\n"
            "\n"
            "> **A bold sentence is not a callout.**\n"
        )
        [callout] = DocsPage(page).callouts()
        self.assertEqual((callout.kind, callout.line, callout.end_line), ("INFO", 1, 3))
        self.assertEqual(
            callout.text,
            "The fallback runs one query per summary; call `->foo()`.",
        )
        self.assertEqual(callout.methods, frozenset({"foo"}))
        self.assertEqual(DocsPage(page).required_callouts(NO_IGNORES), [])

    def test_format_problems_flag_a_dialect_the_parser_does_not_read(self) -> None:
        self.assertEqual(DocsPage(PAGE).format_problems(), [])
        problems = DocsPage(
            "<Warning>\n  Old.\n</Warning>\n"
            "> [!DANGER]\n> New kind.\n"
            "> [!SECURITY-NOTE]\n> Hyphen.\n"
            "export const X = 1;\n  export const Y = 2;\n"
        ).format_problems()
        self.assertEqual(len(problems), 6, problems)
        self.assertIn("unknown alert kind [!DANGER]", problems[2])
        self.assertIn("unknown alert kind [!SECURITY-NOTE]", problems[3])
        self.assertIn("JavaScript export", problems[4])
        self.assertIn("JavaScript export", problems[5])
        self.assertEqual(
            DocsPage("```md\n<Warning>\nexport const X = 1;\n```\n").format_problems(),
            [],
        )
