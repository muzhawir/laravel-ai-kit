#!/usr/bin/env python3
"""ftk - maintenance tooling for the filament-toolkit skill.

Standard library only, Python 3.15 or newer. Run every command from the host
project's root; `ftk.py <command> --help` documents each command's options.

Commands:
  latest           Print the newest stable Filament v5 release on Packagist.
  installed        Print the filament/filament version locked in the host's
                   composer.lock.
  fetch URL        Print a docs page as the other commands read it (inline code
                   unpadded).
  outline URL      Print a docs page's headings, callouts, and rule-like sentences
                   with their line numbers in the `fetch` output.
  review           Print each official section's rules above its page outline,
                   for audits.
  usage            Measure how the host project's files matched by a rule file's
                   `paths` use each call, override, property, trait, and parent.
  diff             Map the docs files changed between two Filament git tags to
                   the rule file that covers each page.
  sync-structure   Add, reorder, and retitle rule file sections to match llms.txt.
  validate         Check the skill against the Rule File Contract.
  init-forbid      Create a draft .filament-toolkit-forbid at the host repository
                   root when there is none.

Exit status: 0 on success, 1 when `validate` reports errors, 2 on a usage or
runtime error (network failure, git failure, unreadable file, docs format the
parser does not recognise).
"""

# The entry point only: the classes live in the ftklib package beside this file.
# This file stays free of syntax newer than Python 3.0, so an older interpreter
# reaches the version check below instead of failing on a SyntaxError.

import pathlib
import sys

REQUIRED_PYTHON = (3, 15)


def main() -> int:
    if sys.version_info < REQUIRED_PYTHON:
        print(
            "ftk: error: Python {}.{} or newer is required; this is {}".format(
                *REQUIRED_PYTHON, sys.version.split()[0]
            ),
            file=sys.stderr,
        )
        return 2
    # `python3 -I` leaves this script's own folder off sys.path; ftklib lives there.
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from ftklib.cli import Cli  # noqa: PLC0415 - importable only after the check

    return Cli.default(__doc__ or "").main(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
