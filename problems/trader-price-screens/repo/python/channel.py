"""Follows the message numbers of one channel."""

from enum import Enum


class Arrival(Enum):
    NEXT = "next"
    AFTER_GAP = "after gap"
    OLD = "old"


class Channel:
    def __init__(self) -> None:
        self.symbols: list[str] = []
        self.last_missing = 0  # the highest number that never came
        self._last = 0

    def arrive(self, number: int) -> Arrival:
        if number <= self._last:
            return Arrival.OLD
        after_gap = number > self._last + 1
        if after_gap:
            self.last_missing = number - 1
        self._last = number
        return Arrival.AFTER_GAP if after_gap else Arrival.NEXT
