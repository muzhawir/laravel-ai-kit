import pathlib
import re
from collections.abc import Mapping
from types import MappingProxyType
from typing import ClassVar

from ftklib.docs_site import DocsSite
from ftklib.frontmatter import Frontmatter
from ftklib.report import Report
from ftklib.rule_doc import RuleDoc
from ftklib.text_check import TextCheck


class SkillMdCheck:
    """Contract rule 2 on the filament-toolkit SKILL.md: its frontmatter, and a
    Rule Index that links every rule file and no other."""

    METADATA: ClassVar[Mapping[str, re.Pattern[str]]] = MappingProxyType(
        {
            "version": re.compile(r"^\d+\.\d+\.\d+$"),
            "filament-version": re.compile(r"^\^5\.\d+$"),
            "reference-version": re.compile(r"^5\.\d+\.\d+$"),
            "references-gateway": re.compile("^" + re.escape(DocsSite.LLMS_URL) + "$"),
            "reference-path-pattern": re.compile(
                "^" + re.escape(DocsSite.BASE) + r"\*$"
            ),
            "updated-at": re.compile(r"^\d{4}-\d{2}-\d{2}$"),
        }
    )
    RULE_LINK_RE: ClassVar[re.Pattern[str]] = re.compile(r"\(rules/([\w-]+)\.md\)")

    def __init__(self, skill: pathlib.Path, text: TextCheck) -> None:
        self._skill: pathlib.Path = skill
        self._text: TextCheck = text

    def check(
        self, path: pathlib.Path, docs: Mapping[str, RuleDoc], report: Report
    ) -> None:
        lines = path.read_text(encoding="utf-8").splitlines()
        frontmatter = Frontmatter.parse(lines)
        for message in frontmatter.errors:
            report.error("SKILL.md", message)
        if frontmatter.values.get("name") != self._skill.name:
            report.error("SKILL.md", f"name must be '{self._skill.name}'")
        if not frontmatter.values.get("description"):
            report.error("SKILL.md", "description is empty")
        metadata = frontmatter.mapping("metadata")
        for key, pattern in self.METADATA.items():
            if not metadata.get(key):
                report.error("SKILL.md", f"metadata.{key} missing")
            elif not pattern.match(metadata[key]):
                report.error(
                    "SKILL.md", f"metadata.{key} is malformed: {metadata[key]!r}"
                )
        body = "\n".join(lines[frontmatter.body_start :])
        for name in docs:
            if f"(rules/{name}.md)" not in body:
                report.error("SKILL.md", f"Rule Index does not link rules/{name}.md")
        linked = {link.group(1) for link in self.RULE_LINK_RE.finditer(body)}
        for target in sorted(linked - set(docs)):
            report.error(
                "SKILL.md", f"Rule Index links a missing file: rules/{target}.md"
            )
        self._text.check("SKILL.md", lines, frontmatter.body_start, report)
