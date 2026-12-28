import pathlib
from collections.abc import Sequence

from ftklib.doc_link import DocLink
from ftklib.ftk_error import FtkError
from ftklib.rule_doc import RuleDoc
from ftklib.rule_file import RuleFile


class RuleSync:
    """The new text of one rule file after aligning its sections with the pages
    llms.txt lists for it, in that order, and a message per change in `messages`.

    Refuses a file it cannot parse safely (frontmatter errors, a section without
    exactly one reference, two sections citing one page), and one whose rewrite
    would drop text: rewriting it would lose or corrupt content.
    """

    def __init__(self, path: pathlib.Path, name: str, links: Sequence[DocLink]) -> None:
        self.path: pathlib.Path = path
        self.name: str = name
        self.links: list[DocLink] = list(links)
        self.messages: list[str] = []

    def render(self) -> str:
        description = "TODO"
        paths = ["TODO"]
        title = self.name.replace("-", " ").capitalize()
        tail = f"---\n\n## {RuleDoc.CONVENTIONS_TITLE}\n\n{RuleDoc.NO_CONVENTIONS}"
        existing: dict[str, str] = {}
        doc = RuleDoc.parse(self.path) if self.path.exists() else None
        if doc is not None:
            self._refuse_unsafe(doc)
            description = doc.frontmatter.string("description") or "TODO"
            paths = doc.paths or ["TODO"]
            h1 = [h for h in doc.headings if h.level == 1]
            title = h1[0].text if h1 else title
            if doc.conventions_heading:
                tail = "---\n\n" + doc.text(
                    doc.conventions_heading.index, len(doc.lines)
                )
            existing = self._existing_sections(doc)
        sections, references = self._aligned_sections(existing)
        text = RuleFile(
            self.name, description, paths, references, title, sections, tail
        ).render()
        if doc is None:
            self.messages.append(f"CREATED  rules/{self.name}.md")
            return text
        self._refuse_lost_lines(doc, text)
        return text

    def _existing_sections(self, doc: RuleDoc) -> dict[str, str]:
        existing: dict[str, str] = {}
        for section in doc.sections:
            if section.url is None:
                raise FtkError(
                    f"rules/{self.path.name}: '## {section.title}' cites no URL"
                )
            existing[section.url] = doc.text(section.heading.index, section.end).rstrip(
                "\n"
            )
        return existing

    def _aligned_sections(
        self, existing: dict[str, str]
    ) -> tuple[list[str], list[str]]:
        """Sections and references in llms.txt order; sections for pages no longer
        listed stay at the end."""
        sections: list[str] = []
        references: list[str] = []
        for link in self.links:
            if link.url in existing:
                section = existing.pop(link.url)
                heading_line = section.splitlines()[0]
                current = heading_line[3:]
                if current != link.heading:
                    section = f"## {link.heading}" + section[len(heading_line) :]
                    self.messages.append(
                        f"RETITLED rules/{self.name}.md: '{current}' -> "
                        f"'{link.heading}' (fix Extends anchors)"
                    )
                sections.append(section)
            else:
                sections.append(
                    f"## {link.heading}\n\n> References: {link.url}\n\nTODO"
                )
                self.messages.append(
                    f"ADDED    rules/{self.name}.md: '## {link.heading}' {link.url}"
                )
            references.append(link.url)
        for url, section in existing.items():
            sections.append(section)
            references.append(url)
            self.messages.append(
                f"REMOVED  rules/{self.name}.md: {url} is no longer listed for this "
                "group (section kept; delete it by hand)"
            )
        return sections, references

    def _refuse_unsafe(self, doc: RuleDoc) -> None:
        problems = list(doc.errors)
        problems += [
            f"'## {s.title}' {s.reference_error}"
            for s in doc.sections
            if s.reference_error
        ]
        urls = [s.url for s in doc.sections if s.url]
        problems += [
            f"two sections cite {url}"
            for url in sorted({u for u in urls if urls.count(u) > 1})
        ]
        problems += [
            f"frontmatter key '{key}' is not part of the Contract"
            for key in doc.frontmatter.values
            if key not in RuleDoc.KEYS
        ]
        if len([h for h in doc.headings if h.level == 1]) > 1:
            problems.append("more than one H1")
        if problems:
            raise FtkError(
                f"rules/{self.path.name}: fix before syncing: " + "; ".join(problems)
            )

    def _refuse_lost_lines(self, doc: RuleDoc, text: str) -> None:
        kept = set(text.split("\n"))
        retitled = {doc.lines[section.heading.index] for section in doc.sections}
        lost = [
            line
            for line in doc.lines[doc.body_start :]
            if line.strip() and line not in kept and line not in retitled
        ]
        if lost:
            raise FtkError(
                f"rules/{self.path.name}: fix before syncing: text outside the "
                "Contract's parts would be lost: "
                + "; ".join(repr(line[:60]) for line in lost[:3])
            )
