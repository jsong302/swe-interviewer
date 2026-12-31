"""The record of the day that we show to auditors and to clients."""


class Journal:
    def __init__(self) -> None:
        self._lines: list[tuple[str, str]] = []  # client, text

    def write(self, client: str, text: str) -> None:
        number = len(self._lines) + 1
        self._lines.append((client, f"{number} {text}"))

    def latest(self, client: str, count: int) -> list[str]:
        """The client's last lines, oldest first."""
        lines = [text for owner, text in self._lines if owner == client]
        return lines[-count:]
