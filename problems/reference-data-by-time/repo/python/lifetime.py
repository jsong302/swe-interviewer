from __future__ import annotations


class Lifetime:
    """When an item exists: from its start until just before its end."""

    def __init__(self, start: int) -> None:
        self._start = start
        self._end: int | None = None

    def end_at(self, time: int | None) -> None:
        self._end = time

    def covers(self, time: int) -> bool:
        return self._start <= time and (self._end is None or time < self._end)
