import pathlib
import subprocess
import tempfile
import textwrap
import unittest
from typing import ClassVar, override

from ftklib.docs_site import DocsSite
from ftklib.git import Git
from ftklib.host_project import HostProject
from ftklib.report import Report
from ftklib.validator import Validator
from tests.fixtures import BASE, VALID_RULE


class ValidatorTest(unittest.TestCase):
    SKILL_MD: ClassVar[str] = textwrap.dedent(
        f"""\
        ---
        name: filament-toolkit
        description: Rules.
        metadata:
          version: "1.0.0"
          filament-version: "^5.0"
          reference-version: "5.9.0"
          references-gateway: "{DocsSite.LLMS_URL}"
          reference-path-pattern: "{BASE}*"
          updated-at: "2026-01-01"
        ---

        # Filament Toolkit

        | [`rules/tables.md`](rules/tables.md) | Tables |
        """
    )

    @override
    def setUp(self) -> None:
        self.directory: tempfile.TemporaryDirectory[str] = tempfile.TemporaryDirectory()
        root = pathlib.Path(self.directory.name)
        subprocess.run(["git", "init", "--quiet", str(root)], check=True)
        (root / "app/Tables").mkdir(parents=True)
        (root / "app/Tables/PostsTable.php").write_text("<?php\n")
        subprocess.run(["git", "-C", str(root), "add", "."], check=True)
        self.skill: pathlib.Path = root / "filament-toolkit"
        (self.skill / "rules").mkdir(parents=True)
        (self.skill / "SKILL.md").write_text(self.SKILL_MD)
        self.root: pathlib.Path = root

    @override
    def tearDown(self) -> None:
        self.directory.cleanup()

    def run_offline(self, forbid: tuple[str, ...] = ()) -> Report:
        return Validator(self.skill, forbid, HostProject(self.root, Git()), None).run()

    def validate(self, rule: str, forbid: tuple[str, ...] = ()) -> list[str]:
        (self.skill / "rules/tables.md").write_text(rule)
        return self.run_offline(forbid).errors

    def test_valid_skill_passes(self) -> None:
        self.assertEqual(self.validate(VALID_RULE), [])

    def assert_error(
        self, rule: str, fragment: str, forbid: tuple[str, ...] = ()
    ) -> None:
        errors = self.validate(rule, forbid)
        self.assertTrue(
            any(fragment in error for error in errors), f"{fragment!r} not in {errors}"
        )

    def test_missing_reference_blockquote(self) -> None:
        self.assert_error(
            VALID_RULE.replace(f"> References: {BASE}tables/overview.md\n", ""),
            "> References:",
        )

    def test_single_reference_written_as_a_list(self) -> None:
        self.assert_error(
            VALID_RULE.replace("> References: ", "> References:\n>\n> - ", 1),
            "must write a single item inline",
        )

    def test_two_references_in_one_section(self) -> None:
        listed = (
            f"> References:\n>\n> - {BASE}tables/overview.md\n"
            f"> - {BASE}tables/columns/text.md"
        )
        self.assert_error(
            VALID_RULE.replace(f"> References: {BASE}tables/overview.md", listed, 1),
            "exactly one reference",
        )

    def test_extends_list_of_two_links_passes(self) -> None:
        listed = (
            "> Extends:\n>\n> - [Overview](#overview)\n"
            "> - [Columns: Text column](#columns-text-column)"
        )
        self.assertEqual(
            self.validate(
                VALID_RULE.replace("> Extends: [Overview](#overview)", listed)
            ),
            [],
        )

    def test_extends_with_two_links_inline(self) -> None:
        inline = (
            "> Extends: [Overview](#overview), "
            "[Columns: Text column](#columns-text-column)"
        )
        self.assert_error(
            VALID_RULE.replace("> Extends: [Overview](#overview)", inline),
            "one link per item",
        )

    def test_extends_single_link_written_as_a_list(self) -> None:
        listed = "> Extends:\n>\n> - [Overview](#overview)"
        self.assert_error(
            VALID_RULE.replace("> Extends: [Overview](#overview)", listed),
            "must write a single item inline",
        )

    def test_extends_list_without_bare_quote_line(self) -> None:
        listed = (
            "> Extends:\n> - [Overview](#overview)\n"
            "> - [Columns: Text column](#columns-text-column)"
        )
        self.assert_error(
            VALID_RULE.replace("> Extends: [Overview](#overview)", listed),
            "bare '>' line",
        )

    def test_unresolved_todo(self) -> None:
        self.assert_error(
            VALID_RULE.replace("No rules beyond the reference.", "TODO"),
            "unresolved TODO",
        )

    def test_sub_heading_in_official_section(self) -> None:
        self.assert_error(
            VALID_RULE.replace(
                "- Call `->deferLoading()`", "### Extra\n\n- Call `->deferLoading()`"
            ),
            "sub-headings",
        )

    def test_extends_to_unknown_anchor(self) -> None:
        self.assert_error(
            VALID_RULE.replace("(#overview)", "(#nope)"),
            "extends unknown official section",
        )

    def test_convention_without_text(self) -> None:
        self.assert_error(
            VALID_RULE.replace("- End every table with `->deferLoading()`.\n", ""),
            "has no rule text",
        )

    def test_convention_text_needs_a_bullet(self) -> None:
        self.assert_error(
            VALID_RULE.replace(
                "- End every table with `->deferLoading()`.", "End every table lazily."
            ),
            "at least one bullet",
        )

    def test_description_must_be_double_quoted(self) -> None:
        for raw in [
            "description: Rules for tables.",
            "description: 'Rules for tables.'",
        ]:
            self.assert_error(
                VALID_RULE.replace('description: "Rules for tables."', raw),
                "description must be written",
            )

    def test_duplicate_convention_title(self) -> None:
        twice = (
            VALID_RULE + "\n### Defer every table\n\n"
            "> Extends: [Overview](#overview)\n\n- Again.\n"
        )
        self.assert_error(twice, "duplicate convention")

    def test_forbidden_identifier(self) -> None:
        self.assert_error(
            VALID_RULE.replace("slow tables", "Acme tables"),
            "forbidden project identifier 'acme'",
            ("acme",),
        )

    def test_paths_must_match_host_files(self) -> None:
        self.assert_error(
            VALID_RULE.replace("app/Tables/*.php", "app/Clusters/**/*.php"),
            "matches no tracked file",
        )

    def test_missing_separator(self) -> None:
        self.assert_error(
            VALID_RULE.replace(
                "---\n\n## Project Conventions", "## Project Conventions"
            ),
            "preceded by",
        )

    def test_separator_without_blank_line_after_it(self) -> None:
        self.assert_error(
            VALID_RULE.replace(
                "---\n\n## Project Conventions", "---\n## Project Conventions"
            ),
            "preceded by",
        )

    def test_rule_index_must_link_every_file(self) -> None:
        (self.skill / "SKILL.md").write_text(
            self.SKILL_MD.replace("(rules/tables.md)", "")
        )
        self.assert_error(VALID_RULE, "Rule Index does not link rules/tables.md")

    def test_rule_index_must_not_link_a_missing_file(self) -> None:
        (self.skill / "SKILL.md").write_text(
            self.SKILL_MD + "| [`rules/gone.md`](rules/gone.md) | Gone |\n"
        )
        self.assert_error(VALID_RULE, "links a missing file: rules/gone.md")

    def test_offline_run_says_what_it_skipped(self) -> None:
        (self.skill / "rules/tables.md").write_text(VALID_RULE)
        report = self.run_offline()
        self.assertTrue(any("offline" in warning for warning in report.warnings))
