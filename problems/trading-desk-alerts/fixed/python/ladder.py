from __future__ import annotations

from bisect import bisect_left, bisect_right, insort
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from condition import Condition


class Ladder:
    """One number of the market, and the conditions that compare it with a limit.

    Each condition has a step: its value differs between the numbers below the step and those from the step on."""

    def __init__(self, number: int | None) -> None:
        self.number = number
        self._steps: list[int] = []  # sorted
        self._conditions: dict[int, dict[Condition, None]] = {}

    def add(self, step: int, condition: Condition) -> None:
        if step not in self._conditions:
            self._conditions[step] = {}
            insort(self._steps, step)
        self._conditions[step][condition] = None

    def remove(self, step: int, condition: Condition) -> None:
        del self._conditions[step][condition]
        if not self._conditions[step]:
            del self._conditions[step]
            del self._steps[bisect_left(self._steps, step)]

    def move_to(self, number: int | None) -> list[Condition]:
        """Returns the conditions whose value is different now."""
        before, self.number = self.number, number
        if before == number:
            return []
        steps = self._steps
        if before is not None and number is not None:
            low, high = min(before, number), max(before, number)
            steps = steps[bisect_right(steps, low) : bisect_right(steps, high)]
        return [condition for step in steps for condition in self._conditions[step]]
