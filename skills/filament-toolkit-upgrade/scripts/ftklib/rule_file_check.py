import re

from ftklib.docs_site import DocsSite
from ftklib.host_project import HostProject
from ftklib.report import Report
from ftklib.rule_doc import RuleDoc
from ftklib.text_check import TextCheck


class RuleFileCheck:
    """The Contract rules `validate` checks inside one rule file: frontmatter,
    body structure, references, conventions, text, and `paths` globs."""

    def __init__(self, text: TextCheck, host: HostProject | None) -> None:
        self._text: TextCheck = text
        self._host: HostProject | None = host

    def check(self, doc: RuleDoc, report: Report) -> None:
        where = f"rules/{doc.path.name}"
        for message in doc.errors:
            report.error(where, message)
        self._frontmatter(where, doc, report)
        self._structure(where, doc, report)
        self._conventions(where, doc, report)
        self._text.check(where, doc.lines, doc.body_start, report)
        self._paths(where, doc, report)

    def _frontmatter(self, where: str, doc: RuleDoc, report: Report) -> None:
        if doc.frontmatter.keys() != list(RuleDoc.KEYS):
            report.error(
                where,
                f"frontmatter keys must be exactly {', '.join(RuleDoc.KEYS)} "
                "in that order",
            )
        if doc.frontmatter.values.get("name") != doc.name:
            report.error(where, f"frontmatter name must be '{doc.name}'")
        description = doc.frontmatter.values.get("description")
        raw = next(
            (
                line
                for line in doc.lines[: doc.body_start]
                if line.startswith("description:")
            ),
            "",
        )
        if (
            not isinstance(description, str)
            or not description
            or TextCheck.TODO_RE.search(description)
            or not re.fullmatch(r'description: "[^"]+"', raw)
        ):
            report.error(
                where,
                'frontmatter description must be written description: "<text>" '
                "without TODO",
            )
        if not doc.paths or any(TextCheck.TODO_RE.search(glob) for glob in doc.paths):
            report.error(
                where,
                "frontmatter paths must be a non-empty list of globs without TODO",
            )
        if not doc.references:
            report.error(where, "frontmatter references must be a non-empty list")
        for url in doc.references:
            if not DocsSite.is_page_url(url):
                report.error(where, f"reference is not a 5.x .md URL: {url}")
            elif DocsSite.rule_name(url) != doc.name:
                report.error(
                    where,
                    f"reference belongs in rules/{DocsSite.rule_name(url)}.md: {url}",
                )
        if len(set(doc.references)) != len(doc.references):
            report.error(where, "duplicate URL in references")

    def _structure(self, where: str, doc: RuleDoc, report: Report) -> None:
        title = RuleDoc.CONVENTIONS_TITLE
        h1 = [h for h in doc.headings if h.level == 1]
        if len(h1) != 1 or (doc.headings and doc.headings[0].level != 1):
            report.error(where, "body must start with exactly one H1")
        if (
            h1
            and doc.sections
            and any(
                line.strip()
                for line in doc.lines[h1[0].index + 1 : doc.sections[0].heading.index]
            )
        ):
            report.error(
                where, "nothing may appear between the H1 and the first H2", h1[0].index
            )
        if doc.conventions_heading is None:
            report.error(where, f"exactly one '## {title}' required")
            return
        if doc.separator is None:
            report.error(
                where,
                f"'## {title}' must be preceded by a blank line, '---', "
                "and a blank line",
                doc.conventions_heading.index,
            )
        if any(
            h.level == RuleDoc.SECTION_LEVEL and h.index > doc.conventions_heading.index
            for h in doc.headings
        ):
            report.error(where, f"'## {title}' must be the last H2")
        for heading in doc.headings:
            if (
                heading.level > RuleDoc.SECTION_LEVEL
                and heading.index < doc.official_end
            ):
                report.error(
                    where,
                    "official sections must not contain sub-headings: "
                    f"'{'#' * heading.level} {heading.text}'",
                    heading.index,
                )
        self._sections(where, doc, report)

    def _sections(self, where: str, doc: RuleDoc, report: Report) -> None:
        if len(doc.sections) != len(doc.references):
            report.error(
                where,
                f"{len(doc.sections)} official H2 sections but "
                f"{len(doc.references)} references",
            )
        for position, section in enumerate(doc.sections):
            expected = (
                doc.references[position] if position < len(doc.references) else None
            )
            if section.reference_error:
                report.error(
                    where,
                    f"'## {section.title}' {section.reference_error}",
                    section.heading.index,
                )
            elif section.url != expected:
                report.error(
                    where,
                    f"'## {section.title}' must cite '{expected}' (frontmatter order)",
                    section.heading.index,
                )
            content = [line for line in doc.section_lines(section) if line.strip()]
            if not content:
                report.error(
                    where,
                    f"'## {section.title}' is empty; write '{RuleDoc.NO_RULES}' if the "
                    "page has no rules",
                    section.heading.index,
                )
            elif RuleDoc.NO_RULES in content and content != [RuleDoc.NO_RULES]:
                report.error(
                    where,
                    f"'## {section.title}' mixes '{RuleDoc.NO_RULES}' with rules",
                    section.heading.index,
                )

    def _conventions(self, where: str, doc: RuleDoc, report: Report) -> None:
        if doc.conventions_heading is None:
            return
        part = RuleDoc.CONVENTIONS_TITLE
        if not doc.conventions:
            if [line for line in doc.conventions_body() if line.strip()] != [
                RuleDoc.NO_CONVENTIONS
            ]:
                report.error(
                    where,
                    f"'## {part}' must contain H3 conventions or the single line "
                    f"'{RuleDoc.NO_CONVENTIONS}'",
                    doc.conventions_heading.index,
                )
            return
        before_first = doc.lines[
            doc.conventions_heading.index + 1 : doc.conventions[0].heading.index
        ]
        if any(line.strip() for line in before_first):
            report.error(
                where,
                f"nothing may appear between '## {part}' and its first H3",
                doc.conventions_heading.index,
            )
        titles: set[str] = set()
        for convention in doc.conventions:
            title = convention.heading.text
            if title in titles:
                report.error(
                    where,
                    f"duplicate convention '### {title}'",
                    convention.heading.index,
                )
            titles.add(title)
            if convention.extends_line is None:
                report.error(
                    where,
                    f"convention '### {title}' must be followed by "
                    "'> Extends: [<Heading>](#<anchor>)'",
                    convention.heading.index,
                )
                continue
            if convention.extends_error:
                report.error(
                    where,
                    f"convention '### {title}' Extends {convention.extends_error}",
                    convention.extends_line,
                )
            elif not convention.links:
                report.error(
                    where,
                    f"convention '### {title}' has no Extends link",
                    convention.extends_line,
                )
            rest = doc.lines[
                (convention.extends_end or convention.extends_line + 1) : convention.end
            ]
            if not any(line.startswith("- ") for line in rest):
                report.error(
                    where,
                    f"convention '### {title}' has no rule text (at least one bullet)",
                    convention.heading.index,
                )

    def _paths(self, where: str, doc: RuleDoc, report: Report) -> None:
        if self._host is None:
            report.warn(
                where,
                "not inside a git repository; paths not checked against the host "
                "project",
            )
            return
        for glob in doc.paths:
            if not self._host.tracked_files(glob):
                report.error(
                    where,
                    f"paths glob matches no tracked file in the host project: {glob}",
                )
