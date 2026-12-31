from __future__ import annotations

from bisect import bisect_left, insort

from fact import Fact


class History:
    """The records of one field of one item. Nothing accepted is ever thrown away."""

    def __init__(self) -> None:
        self._accepted: dict[int, list[Fact]] = {}  # by time, oldest message first
        self._times: list[int] = []  # in order, only those whose latest record is not withdrawn

    def accept(self, fact: Fact) -> bool:
        """Takes a load or a withdrawal, unless one with the same or a higher revision came before."""
        earlier = self._accepted.setdefault(fact.time, [])
        if earlier and fact.revision <= earlier[-1].revision:
            return False
        was_counted = bool(earlier) and not earlier[-1].withdrawn
        earlier.append(fact)
        if was_counted and fact.withdrawn:
            del self._times[bisect_left(self._times, fact.time)]
        elif not was_counted and not fact.withdrawn:
            insort(self._times, fact.time)
        return True

    def at(self, time: int) -> Fact | None:
        """The record in force at a time."""
        latest = max((start for start in self._times if start <= time), default=None)
        return None if latest is None else self._accepted[latest][-1]

    def at_version(self, time: int, version: int) -> Fact | None:
        """The record that was in force at a time, going by what had arrived at that version."""
        best = None
        for start, facts in self._accepted.items():
            if start <= time and (best is None or start > best.time):
                known = next((f for f in reversed(facts) if f.version <= version), None)
                if known is not None and not known.withdrawn:
                    best = known
        return best
