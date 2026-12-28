from collections.abc import Mapping

from ftklib.report import Report
from ftklib.rule_doc import RuleDoc


class ExtendsCheck:
    """Contract rule 8 across rule files: every `Extends` link resolves to an
    official heading."""

    def check(self, docs: Mapping[str, RuleDoc], report: Report) -> None:
        for doc in docs.values():
            for convention in doc.conventions:
                for link in convention.links:
                    target, _, anchor = link.partition("#")
                    target_name = target.removesuffix(".md") if target else doc.name
                    if (
                        target_name not in docs
                        or anchor not in docs[target_name].anchors
                    ):
                        report.error(
                            f"rules/{doc.path.name}",
                            f"convention '### {convention.heading.text}' extends "
                            f"unknown official section '{link}'",
                            convention.extends_line,
                        )
