from __future__ import annotations

from collections.abc import Callable

from fact import Fact
from history import History
from item import Item

SYMBOL = "symbol"


class Resolver:
    """Works out the value of a field at a time."""

    def value(self, item: Item, field: str, time: int) -> str | None:
        if not item.lifetime.covers(time):
            return None
        return self._look_up(item, field, lambda history: history.at(time))

    def value_at_version(self, item: Item, field: str, time: int, version: int) -> str | None:
        if not item.lifetime.covered(time, version):
            return None
        record = item.history(field).at_version(time, version)
        if record is not None and record.value is not None:
            return record.value
        if item.parent is None or field == SYMBOL:
            return None
        return self._look_up(item.parent, field, lambda history: history.at(time))

    def facts(self, item: Item, time: int) -> dict[str, str]:
        """Every field that has a value at a time, whether its own or a parent's."""
        fields, source = set(), item
        while source is not None:
            fields |= source.fields()
            source = source.parent
        values = {field: self.value(item, field, time) for field in fields}
        return {field: value for field, value in values.items() if value is not None}

    def _look_up(self, item: Item | None, field: str, in_force: Callable[[History], Fact | None]) -> str | None:
        while item is not None:
            fact = in_force(item.history(field))
            if fact is not None and fact.value is not None:
                return fact.value
            item = item.parent if field != SYMBOL else None
        return None
