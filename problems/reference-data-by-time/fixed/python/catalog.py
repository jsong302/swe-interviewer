from __future__ import annotations

from fact import Fact
from item import Item
from resolver import SYMBOL, Resolver
from symbols import Symbols


class Catalog:
    """Facts about instruments, at any moment."""

    def __init__(self) -> None:
        self._items: dict[str, Item] = {}
        self._resolver = Resolver()
        self._symbols = Symbols()
        self._version = 0

    def add(self, id: str, parent: str | None, start: int) -> bool:
        if id in self._items or (parent is not None and parent not in self._items):
            return False
        self._version += 1
        above = None if parent is None else self._items[parent]
        self._items[id] = Item(id, above, len(self._items), start, self._version)
        return True

    def end(self, id: str, time: int | None) -> bool:
        item = self._items.get(id)
        if item is None:
            return False
        self._version += 1
        item.lifetime.end_at(time, self._version)
        return True

    def load(self, id: str, field: str, time: int, value: str | None, revision: int) -> bool:
        if not self._accept(id, field, Fact(time, value, revision, self._version + 1)):
            return False
        if field == SYMBOL and value is not None:
            self._symbols.note(value, self._items[id])
        return True

    def withdraw(self, id: str, field: str, time: int, revision: int) -> bool:
        return self._accept(id, field, Fact(time, None, revision, self._version + 1, withdrawn=True))

    def version(self) -> int:
        return self._version

    def value(self, id: str, field: str, time: int) -> str | None:
        item = self._items.get(id)
        return None if item is None else self._resolver.value(item, field, time)

    def valueAtVersion(self, id: str, field: str, time: int, version: int) -> str | None:
        item = self._items.get(id)
        return None if item is None else self._resolver.value_at_version(item, field, time, version)

    def facts(self, id: str, time: int) -> dict[str, str]:
        item = self._items.get(id)
        return {} if item is None else self._resolver.facts(item, time)

    def find(self, symbol: str, time: int) -> str | None:
        item = self._symbols.find(symbol, time)
        return None if item is None else item.id

    def _accept(self, id: str, field: str, fact: Fact) -> bool:
        item = self._items.get(id)
        if item is None or not item.history(field).accept(fact):
            return False
        self._version = fact.version
        return True
