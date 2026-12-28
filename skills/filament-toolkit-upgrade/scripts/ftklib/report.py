class Report:
    """The errors and warnings of one `validate` run, one line each; `line` is a
    0-based line number."""

    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, where: str, message: str, line: int | None = None) -> None:
        self.errors.append(f"ERROR {self._location(where, line)}: {message}")

    def warn(self, where: str, message: str, line: int | None = None) -> None:
        self.warnings.append(f"WARN  {self._location(where, line)}: {message}")

    @staticmethod
    def _location(where: str, line: int | None) -> str:
        return f"{where}:{line + 1}" if line is not None else where
