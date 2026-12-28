import re
from typing import ClassVar, final


@final
class CodeTokens:
    """Every call, override, static property, trait, parent, and interface one PHP
    file uses, as the tokens `usage` counts."""

    PATTERNS: ClassVar[tuple[tuple[re.Pattern[str], str], ...]] = (
        (re.compile(r"->(\w+)\("), "->{0}()"),
        (re.compile(r"->(\w+)\(([^()\n]{1,60})\)"), "->{0}({1})"),
        (re.compile(r"\b([A-Z]\w+)::(\w+)\("), "{0}::{1}()"),
        (re.compile(r"function (\w+)\("), "function {0}()"),
        (
            re.compile(r"(?:public|protected|private) static [^$;(]*\$(\w+)"),
            "static ${0}",
        ),
    )
    TRAIT_USE_RE: ClassVar[re.Pattern[str]] = re.compile(
        r"^[ \t]+use ([\\\w][\\\w,\s]*?)\s*(?:;|\{)", re.MULTILINE
    )
    CLASS_HEADER_RE: ClassVar[re.Pattern[str]] = re.compile(
        r"^(?:final |abstract |readonly )*(?:class|enum|interface) [^{]*", re.MULTILINE
    )

    @classmethod
    def scan(cls, text: str) -> set[str]:
        tokens: set[str] = set()
        for pattern, template in cls.PATTERNS:
            for match in pattern.finditer(text):
                tokens.add(
                    template.format(*(group.strip() for group in match.groups()))
                )
        for trait_use in cls.TRAIT_USE_RE.finditer(text):
            tokens |= {
                f"use {name.strip().lstrip(chr(92))}; (trait)"
                for name in trait_use.group(1).split(",")
                if name.strip()
            }
        for found in cls.CLASS_HEADER_RE.finditer(text):
            header = found.group(0)
            tokens |= {
                f"extends {parent.group(1)}"
                for parent in re.finditer(r"extends\s+([\\\w]+)", header)
            }
            for interfaces in re.finditer(r"implements\s+([\\\w,\s]+)", header):
                tokens |= {
                    f"implements {name.strip()}"
                    for name in interfaces.group(1).split(",")
                    if name.strip()
                }
        return tokens
