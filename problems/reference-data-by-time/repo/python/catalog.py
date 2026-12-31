from __future__ import annotations

from fact import Fact
from item import Item
from resolver import Resolver
from symbols import Symbols


class Catalog:
    """Facts about instruments, at any moment."""

    def __init__(self) -> None:
        self._items: dict[str, Item] = {}
        self._resolver = Resolver()
        self._symbols = Symbols(self._items.values())

    def add(self, id: str, parent: str | None, start: int) -> bool:
        if id in self._items or (parent is not None and parent not in self._items):
            return False
        above = None if parent is None else self._items[parent]
        self._items[id] = Item(id, above, len(self._items), start)
        return True

    def end(self, id: str, time: int | None) -> bool:
        item = self._items.get(id)
        if item is None:
            return False
        item.lifetime.end_at(time)
        return True

    def load(self, id: str, field: str, time: int, value: str | None, revision: int) -> bool:
        item = self._items.get(id)
        if item is None or not item.history(field).load(Fact(time, value, revision)):
            return False
        self._resolver.changed(item, field)
        return True

    def withdraw(self, id: str, field: str, time: int, revision: int) -> bool:
        item = self._items.get(id)
        if item is None or not item.history(field).withdraw(time, revision):
            return False
        self._resolver.changed(item, field)
        return True

    def value(self, id: str, field: str, time: int) -> str | None:
        item = self._items.get(id)
        return None if item is None else self._resolver.value(item, field, time)

    def facts(self, id: str, time: int) -> dict[str, str]:
        item = self._items.get(id)
        return {} if item is None else self._resolver.facts(item, time)

    def find(self, symbol: str, time: int) -> str | None:
        item = self._symbols.find(symbol, time)
        return None if item is None else item.id
