"""The record of the day that we show to auditors and to clients."""

from collections import defaultdict


class Journal:
    def __init__(self) -> None:
        self._lines: defaultdict[str, list[str]] = defaultdict(list)  # by client

    def write(self, client: str, text: str) -> None:
        lines = self._lines[client]
        lines.append(f"{len(lines) + 1} {text}")

    def latest(self, client: str, count: int) -> list[str]:
        """The client's last lines, oldest first."""
        return self._lines[client][-count:]
