"""The record of the day that we show to auditors and to clients."""

from collections import defaultdict


class Journal:
    def __init__(self) -> None:
        self._count = 0
        self._lines: defaultdict[str, list[str]] = defaultdict(list)  # by client

    def write(self, client: str, text: str) -> None:
        self._count += 1
        self._lines[client].append(f"{self._count} {text}")

    def latest(self, client: str, count: int) -> list[str]:
        """The client's last lines, oldest first."""
        return self._lines[client][-count:]
