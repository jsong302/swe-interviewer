from __future__ import annotations

from item import Item
from resolver import SYMBOL


class Symbols:
    """Finds the item behind a symbol."""

    def __init__(self) -> None:
        # Every item that ever had the symbol. Which of them has it at a given time is up to their histories.
        self._ever_used: dict[str, dict[str, Item]] = {}

    def note(self, symbol: str, item: Item) -> None:
        self._ever_used.setdefault(symbol, {})[item.id] = item

    def find(self, symbol: str, time: int) -> Item | None:
        best, best_rank = None, None
        for item in self._ever_used.get(symbol, {}).values():
            fact = item.history(SYMBOL).at(time)
            if fact is None or fact.value != symbol or not item.lifetime.covers(time):
                continue
            rank = (fact.time, -item.order)
            if best_rank is None or rank > best_rank:
                best, best_rank = item, rank
        return best
