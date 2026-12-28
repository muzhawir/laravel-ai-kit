import pathlib
from collections.abc import Sequence

from ftklib.docs_check import DocsCheck
from ftklib.extends_check import ExtendsCheck
from ftklib.ftk_error import FtkError
from ftklib.host_project import HostProject
from ftklib.report import Report
from ftklib.rule_doc import RuleDoc
from ftklib.rule_file_check import RuleFileCheck
from ftklib.skill_md_check import SkillMdCheck
from ftklib.text_check import TextCheck


class Validator:
    """Checks the Rule File Contract rules marked `validate` in the upgrade skill's
    SKILL.md; `docs` is None for an offline run."""

    def __init__(
        self,
        skill: pathlib.Path,
        forbid: Sequence[str],
        host: HostProject | None,
        docs: DocsCheck | None,
    ) -> None:
        self._skill: pathlib.Path = skill
        self._text: TextCheck = TextCheck(forbid)
        self._host: HostProject | None = host
        self._docs: DocsCheck | None = docs

    def run(self) -> Report:
        skill_md = self._skill / "SKILL.md"
        if not skill_md.is_file():
            raise FtkError(f"{skill_md} not found")
        rule_paths = sorted((self._skill / "rules").glob("*.md"))
        if not rule_paths:
            raise FtkError(f"no rule files in {self._skill / 'rules'}")
        docs = {path.stem: RuleDoc.parse(path) for path in rule_paths}
        report = Report()
        SkillMdCheck(self._skill, self._text).check(skill_md, docs, report)
        rule_file_check = RuleFileCheck(self._text, self._host)
        for doc in docs.values():
            rule_file_check.check(doc, report)
        ExtendsCheck().check(docs, report)
        if self._docs is not None:
            self._docs.check(docs, report)
        else:
            report.warn(
                "validate",
                "offline: not checked: llms.txt coverage and order, excluded "
                "references, page titles, HTTP status, docs dialect, callouts, and "
                "method and class mentions",
            )
        return report
