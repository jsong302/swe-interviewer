class Journal:
    """The record of the day."""

    def __init__(self) -> None:
        self._lines: list[str] = []

    def write(self, line: str) -> None:
        self._lines.append(line)

    def since(self, count: int) -> list[str]:
        """Everything after the first `count` lines."""
        return self._lines[count:]
