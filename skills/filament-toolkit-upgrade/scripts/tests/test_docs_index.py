import unittest

from ftklib.doc_link import DocLink
from ftklib.docs_site import DocsSite
from ftklib.exclusions import Exclusions
from ftklib.llms_index import LlmsIndex
from tests.fixtures import BASE


class DocsIndexTest(unittest.TestCase):
    def test_parse_llms_keeps_only_v5_pages(self) -> None:
        text = (
            f"- [Overview]({BASE}tables/overview.md)\n"
            "- [Old](https://filamentphp.com/docs/3.x/tables/overview.md)\n"
        )
        self.assertEqual(
            LlmsIndex.parse(text).links,
            (DocLink("Overview", f"{BASE}tables/overview.md"),),
        )

    def test_headings_and_rule_names(self) -> None:
        self.assertEqual(
            DocLink("Text column", f"{BASE}tables/columns/text.md").heading,
            "Columns: Text column",
        )
        self.assertEqual(
            DocLink("Overview", f"{BASE}tables/overview.md").heading, "Overview"
        )
        self.assertEqual(
            DocLink("Text", f"{BASE}forms/custom-fields/text.md").heading,
            "Custom fields: Text",
        )
        self.assertEqual(
            DocsSite.rule_name(f"{BASE}panel-configuration.md"), "navigation"
        )

    def test_exclusions(self) -> None:
        exclusions = Exclusions(("introduction/", "deployment.md"))
        self.assertTrue(exclusions.excludes(f"{BASE}introduction/ai.md"))
        self.assertTrue(exclusions.excludes(f"{BASE}deployment.md"))
        self.assertFalse(exclusions.excludes(f"{BASE}tables/overview.md"))

    def test_repo_path_to_url(self) -> None:
        self.assertEqual(
            DocsSite.url_for_repo_path(
                "packages/tables/docs/02-columns/01-overview.md"
            ),
            f"{BASE}tables/columns/overview.md",
        )
        self.assertEqual(
            DocsSite.url_for_repo_path("docs/03-resources/01-overview.md"),
            f"{BASE}resources/overview.md",
        )
        self.assertIsNone(DocsSite.url_for_repo_path("packages/tables/src/Table.php"))
