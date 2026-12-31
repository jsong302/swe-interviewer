from __future__ import annotations

from collections.abc import Collection

from item import Item
from resolver import SYMBOL


class Symbols:
    """Finds the item behind a symbol."""

    def __init__(self, items: Collection[Item]) -> None:
        self._items = items

    def find(self, symbol: str, time: int) -> Item | None:
        best, best_since = None, None
        for item in self._items:
            fact = item.history(SYMBOL).at(time)
            if fact is None or fact.value != symbol or not item.lifetime.covers(time):
                continue
            if best_since is None or fact.time > best_since:
                best, best_since = item, fact.time
        return best
