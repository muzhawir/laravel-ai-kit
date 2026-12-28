import re
from typing import ClassVar

from ftklib.callout_ignores import CalloutIgnores
from ftklib.docs_page import DocsPage
from ftklib.ftk_error import FtkError


class PageOutline:
    """A page's headings, callouts, and rule-like sentences, each prefixed with its
    line number.

    Every prose line under a heading about security or authorization is kept, signal
    words or not. Ends with the `IMPORTS:` and `CALLOUTS REQUIRING A BULLET:` summary
    lines.
    """

    SIGNAL_RE: ClassVar[re.Pattern[str]] = re.compile(
        r"\b(by default|defaults? to|must|cannot|can't|can not|don't|do not|does not|"
        r"doesn't|is not|isn't|are not|aren't|may not|never|only|instead|deprecated|"
        r"note that|make sure|required|requires|security|unless|avoid|careful|won't|"
        r"will not|should|recommend\w*|important|overrid\w*|conflict\w*|incompatible|"
        r"not supported|no longer)\b",
        re.IGNORECASE,
    )
    # Headings under which every prose line is printed, signal words or not.
    ALWAYS_OUTLINE_HEADING_RE: ClassVar[re.Pattern[str]] = re.compile(
        r"security|authoriz", re.IGNORECASE
    )
    IMPORT_RE: ClassVar[re.Pattern[str]] = re.compile(
        r"^\s*(?:>\s?)*use (Filament\\[\w\\]+);"
    )
    SUB_HEADING_RE: ClassVar[re.Pattern[str]] = re.compile(r"^(#{2,4}) (.+)$")

    def __init__(self, page: DocsPage, ignores: CalloutIgnores) -> None:
        self._page: DocsPage = page
        self._ignores: CalloutIgnores = ignores

    def lines(self) -> list[str]:
        problems = self._page.format_problems()
        if problems:
            raise FtkError(
                "docs format not recognised, update ftk.py: " + "; ".join(problems[:3])
            )
        lines, inside = self._page.markdown.lines, self._page.markdown.fenced
        starts = {callout.line: callout for callout in self._page.callouts()}
        covered = {
            number
            for callout in starts.values()
            for number in range(callout.line, callout.end_line + 1)
        }
        imports: dict[str, int] = {}
        found: list[str] = []
        # (heading level, heading is about security) of the enclosing headings.
        stack: list[tuple[int, bool]] = []
        seen_h2 = False
        for number, line in enumerate(lines, start=1):
            if inside[number - 1]:
                if match := self.IMPORT_RE.match(line):
                    imports[match.group(1)] = imports.get(match.group(1), 0) + 1
            elif number in starts:
                found.append(f"{number}: [{starts[number].kind}] {starts[number].text}")
            elif number in covered:
                continue
            elif match := self.SUB_HEADING_RE.match(line):
                seen_h2 = True
                level = len(match.group(1))
                stack = [entry for entry in stack if entry[0] < level]
                stack.append(
                    (level, bool(self.ALWAYS_OUTLINE_HEADING_RE.search(match.group(2))))
                )
                found.append(f"{number}: {line}")
            elif not seen_h2 and line.lstrip().startswith(">"):
                # The "Filament 5.x documentation" / "Source:" notice under the H1.
                continue
            elif (line.strip() and not line.lstrip().startswith(("<", "!["))) and (
                any(security for _, security in stack) or self.SIGNAL_RE.search(line)
            ):
                found.append(f"{number}: {line.strip()}")
        ranked = sorted(imports.items(), key=lambda item: (-item[1], item[0]))
        found.append(
            "IMPORTS: " + ", ".join(f"{name} x{count}" for name, count in ranked)
        )
        found.append(
            "CALLOUTS REQUIRING A BULLET: "
            f"{len(self._page.required_callouts(self._ignores))}"
        )
        return found
