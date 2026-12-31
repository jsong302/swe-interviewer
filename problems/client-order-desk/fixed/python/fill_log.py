"""Recognises fills that the exchange sends again."""

from collections import defaultdict


class FillLog:
    def __init__(self) -> None:
        self._seen: defaultdict[str, set[int]] = defaultdict(set)

    def is_new(self, order_id: str, number: int) -> bool:
        """Whether this fill has not been seen before. Remembers it."""
        seen = self._seen[order_id]
        if number in seen:
            return False
        seen.add(number)
        return True
