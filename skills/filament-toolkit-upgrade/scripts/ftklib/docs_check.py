import re
from collections.abc import Mapping
from http import HTTPStatus

# About 13 ms to import, and only an online run needs it.
lazy import concurrent.futures

from ftklib.callout_ignores import CalloutIgnores
from ftklib.docs_page import DocsPage
from ftklib.exclusions import Exclusions
from ftklib.http_client import HttpClient
from ftklib.inline_code import InlineCode
from ftklib.llms_index import LlmsIndex
from ftklib.page_source import PageSource
from ftklib.report import Report
from ftklib.rule_doc import RuleDoc


class DocsCheck:
    """The Contract rules `validate` checks against the live docs (online only):
    llms.txt coverage and order, excluded references, page titles, HTTP status,
    docs dialect, callouts, and method and class mentions."""

    def __init__(
        self,
        http: HttpClient,
        pages: PageSource,
        ignores: CalloutIgnores,
        exclusions: Exclusions,
    ) -> None:
        self._http: HttpClient = http
        self._pages: PageSource = pages
        self._ignores: CalloutIgnores = ignores
        self._exclusions: Exclusions = exclusions

    def check(self, docs: Mapping[str, RuleDoc], report: Report) -> None:
        index = LlmsIndex.fetch(self._http)
        owner = {url: doc for doc in docs.values() for url in doc.references}
        self._coverage(docs, index, owner, report)
        urls = sorted(owner)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            statuses = list(pool.map(self._http.status, urls))
        checked = 0
        alerts_seen = 0
        for url, status in zip(urls, statuses, strict=True):
            if status != HTTPStatus.OK:
                report.error(
                    f"rules/{owner[url].path.name}", f"HTTP {status} for {url}"
                )
            else:
                checked += 1
                alerts_seen += self.check_section(owner[url], url, report)
        if checked and not alerts_seen:
            report.error(
                "docs",
                f"no callout found on any of {checked} pages: the docs format has "
                "probably changed; update ftk.py",
            )

    def check_section(self, doc: RuleDoc, url: str, report: Report) -> int:
        """Check the official section of `doc` citing `url` against that page;
        returns the number of callouts on the page (0 when no section cites it)."""
        section = next(
            (section for section in doc.sections if section.url == url), None
        )
        if section is None:
            return 0
        where = f"rules/{doc.path.name}"
        title, line = section.title, section.heading.index
        page = DocsPage(self._pages.page(url))
        for problem in page.format_problems():
            report.error(
                where,
                f"'## {title}': {url} {problem}; update ftk.py before trusting this "
                "check",
                line,
            )
        callouts = page.callouts()
        content = "\n".join(doc.section_lines(section))
        bullets = sum(1 for text in doc.section_lines(section) if text.startswith("- "))
        required = page.required_callouts(self._ignores)
        if bullets < len(required):
            report.error(
                where,
                f"'## {title}': {len(required)} IMPORTANT/WARNING/CAUTION "
                f"callout(s) in {url} but only {bullets} bullet(s)",
                line,
            )
        for callout in required:
            if callout.methods and not any(
                InlineCode.mentions(content, method) for method in callout.methods
            ):
                names = ", ".join(f"{method}()" for method in sorted(callout.methods))
                report.error(
                    where,
                    f"'## {title}': {callout.kind} about {names} "
                    f"(page line {callout.line}) is not reflected",
                    line,
                )
        methods = {call.group(1) for call in re.finditer(r"->(\w+)\(", content)}
        for method in sorted(methods):
            if not page.mentions(method):
                report.error(
                    where, f"'## {title}': ->{method}() does not appear in {url}", line
                )
        classes = {
            name.group(0) for name in re.finditer(r"Filament(?:\\+\w+)+", content)
        }
        for fqcn in sorted(classes):
            short = re.split(r"\\+", fqcn)[-1]
            if not re.search(rf"\b{re.escape(short)}\b", page.text):
                report.error(
                    where, f"'## {title}': {fqcn} does not appear in {url}", line
                )
        return len(callouts)

    def _coverage(
        self,
        docs: Mapping[str, RuleDoc],
        index: LlmsIndex,
        owner: Mapping[str, RuleDoc],
        report: Report,
    ) -> None:
        by_url = index.by_url()
        wanted = self._exclusions.covered(index.links)
        for link in wanted:
            if link.url not in owner:
                report.error(
                    "coverage",
                    f"llms.txt page not covered by any rule file: {link.url}",
                )
        for url, doc in owner.items():
            if url not in by_url:
                report.error(
                    f"rules/{doc.path.name}",
                    f"reference no longer listed in llms.txt: {url}",
                )
            elif self._exclusions.excludes(url):
                report.error(
                    f"rules/{doc.path.name}",
                    f"reference is excluded by config/exclusions.txt: {url}",
                )
        for doc in docs.values():
            where = f"rules/{doc.path.name}"
            listed = [link.url for link in wanted if link.url in doc.references]
            if listed != [
                url
                for url in doc.references
                if url in by_url and not self._exclusions.excludes(url)
            ]:
                report.error(where, "references are not in llms.txt order")
            for section in doc.sections:
                link = by_url.get(section.url or "")
                if link and section.title != link.heading:
                    report.error(
                        where,
                        f"'## {section.title}' must be titled '{link.heading}'",
                        section.heading.index,
                    )
