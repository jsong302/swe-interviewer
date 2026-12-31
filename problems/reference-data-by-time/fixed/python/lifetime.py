from __future__ import annotations


class Lifetime:
    """When an item exists: from its start until just before its end."""

    def __init__(self, start: int, version: int) -> None:
        self._start = start
        self._ends: list[tuple[int, int | None]] = [(version, None)]  # (version, end), oldest first

    def end_at(self, time: int | None, version: int) -> None:
        self._ends.append((version, time))

    def covers(self, time: int) -> bool:
        return self._start <= time and self._is_before(time, self._ends[-1][1])

    def covered(self, time: int, version: int) -> bool:
        """What `covers` said at that version, which is no for an item not added yet."""
        for since, end in reversed(self._ends):
            if since <= version:
                return self._start <= time and self._is_before(time, end)
        return False

    @staticmethod
    def _is_before(time: int, end: int | None) -> bool:
        return end is None or time < end
