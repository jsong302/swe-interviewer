from __future__ import annotations

from fact import Fact


class History:
    """The records of one field of one item."""

    def __init__(self) -> None:
        self._facts: dict[int, Fact] = {}

    def load(self, fact: Fact) -> bool:
        if not self._is_newer(fact.time, fact.revision):
            return False
        self._facts[fact.time] = fact
        return True

    def withdraw(self, time: int, revision: int) -> bool:
        if not self._is_newer(time, revision):
            return False
        self._facts.pop(time, None)
        return True

    def at(self, time: int) -> Fact | None:
        """The record in force at a time."""
        begun = [fact for fact in self._facts.values() if fact.time <= time]
        return max(begun, key=lambda fact: fact.time, default=None)

    def _is_newer(self, time: int, revision: int) -> bool:
        current = self._facts.get(time)
        return current is None or revision > current.revision
