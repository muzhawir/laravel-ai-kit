import argparse


class Arguments(argparse.Namespace):
    """The parsed command line. The parser sets `command_name` and the options of
    the chosen command only, so a command reads only the attributes it adds."""

    command_name: str
    url: str
    skill: str
    rule: str
    section: list[str]
    only: str
    min_share: float
    repo: str
    from_tag: str
    to_tag: str
    dry_run: bool
    forbid: str
    forbid_file: str
    offline: bool
