import pathlib
import unittest

from ftklib.frontmatter import Frontmatter
from ftklib.heading import Heading
from ftklib.inline_code import InlineCode
from ftklib.markdown_lines import MarkdownLines
from ftklib.rule_doc import RuleDoc
from tests.fixtures import BASE, VALID_RULE


class MarkdownModelTest(unittest.TestCase):
    def test_slug_matches_github_anchors(self) -> None:
        self.assertEqual(Heading.slug("Columns: Text column"), "columns-text-column")
        self.assertEqual(
            Heading.slug("Multi-factor authentication"), "multi-factor-authentication"
        )
        self.assertEqual(
            Heading.slug("Modular architecture (DDD)"), "modular-architecture-ddd"
        )

    def test_frontmatter_scalars_lists_and_maps(self) -> None:
        lines = [
            "---",
            'name: "x"',
            "paths:",
            '  - "a/*.php"',
            "metadata:",
            '  version: "1.0.0"',
            "---",
            "body",
        ]
        frontmatter = Frontmatter.parse(lines)
        self.assertEqual(
            frontmatter.values,
            {"name": "x", "paths": ["a/*.php"], "metadata": {"version": "1.0.0"}},
        )
        self.assertEqual(frontmatter.body_start, 7)
        self.assertEqual(frontmatter.errors, [])

    def test_frontmatter_reports_bad_lines(self) -> None:
        self.assertEqual(Frontmatter.parse(["body"]).errors, ["missing frontmatter"])
        self.assertEqual(
            Frontmatter.parse(["---", "a: b"]).errors, ["unterminated frontmatter"]
        )
        self.assertEqual(len(Frontmatter.parse(["---", "  - orphan", "---"]).errors), 1)

    def test_headings_skip_fenced_code(self) -> None:
        lines = [
            "# A",
            "```php",
            "## not a heading",
            "```",
            "~~~",
            "### neither",
            "~~~",
            "## B",
        ]
        self.assertEqual([h.text for h in MarkdownLines(lines).headings()], ["A", "B"])

    def test_four_backtick_fence_holds_a_three_backtick_one(self) -> None:
        lines = ["````md", "```php", "## inside", "```", "````", "## B"]
        self.assertEqual([h.text for h in MarkdownLines(lines).headings()], ["B"])

    def test_parse_rule_sections_and_conventions(self) -> None:
        doc = RuleDoc.parse(pathlib.Path("tables.md"), VALID_RULE)
        self.assertEqual(
            [s.title for s in doc.sections], ["Overview", "Columns: Text column"]
        )
        self.assertEqual(doc.sections[0].url, f"{BASE}tables/overview.md")
        self.assertEqual(doc.anchors, {"overview", "columns-text-column"})
        self.assertIsNotNone(doc.separator)
        self.assertEqual(doc.conventions[0].links, ["#overview"])

    def test_unpad_inline_code(self) -> None:
        self.assertEqual(
            InlineCode.unpad("the ` data ` column uses ` json() `"),
            "the `data` column uses `json()`",
        )
        self.assertEqual(InlineCode.unpad("`a` and ` b `"), "`a` and `b`")
        self.assertEqual(InlineCode.unpad("` `"), "` `")

    def test_mentions_needs_a_word_boundary(self) -> None:
        self.assertTrue(InlineCode.mentions("Call `->label('x')`.", "label"))
        self.assertTrue(
            InlineCode.mentions("Use the ` deferLoading ` method.", "deferLoading")
        )
        self.assertFalse(InlineCode.mentions("Call `relabel()` to rename it.", "label"))
        self.assertFalse(InlineCode.mentions("$label('x')", "label"))
