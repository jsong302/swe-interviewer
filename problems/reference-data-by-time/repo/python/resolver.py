from __future__ import annotations

from item import Item

SYMBOL = "symbol"


class Resolver:
    """Works out the value of a field at a time.

    Systems ask for the same few facts all day, so answers are remembered until the field changes."""

    def __init__(self) -> None:
        self._remembered: dict[tuple[Item, str], dict[int, str | None]] = {}

    def value(self, item: Item, field: str, time: int) -> str | None:
        if not item.lifetime.covers(time):
            return None
        answers = self._remembered.setdefault((item, field), {})
        if time not in answers:
            answers[time] = self._look_up(item, field, time)
        return answers[time]

    def facts(self, item: Item, time: int) -> dict[str, str]:
        """Every field that has a value at a time, whether its own or a parent's."""
        fields, source = set(), item
        while source is not None:
            fields |= source.fields()
            source = source.parent
        values = {field: self.value(item, field, time) for field in fields}
        return {field: value for field, value in values.items() if value is not None}

    def changed(self, item: Item, field: str) -> None:
        """Must be called after each change to an item's records."""
        self._remembered.pop((item, field), None)

    def _look_up(self, item: Item | None, field: str, time: int) -> str | None:
        while item is not None:
            fact = item.history(field).at(time)
            if fact is not None and fact.value is not None:
                return fact.value
            item = item.parent if field != SYMBOL else None
        return None
