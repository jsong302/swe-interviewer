from __future__ import annotations

from history import History
from lifetime import Lifetime


class Item:
    """An instrument, or something that instruments share facts through."""

    def __init__(self, id: str, parent: Item | None, order: int, start: int, version: int) -> None:
        self.id = id
        self.parent = parent
        self.order = order
        self.lifetime = Lifetime(start, version)
        self._histories: dict[str, History] = {}

    def history(self, field: str) -> History:
        """The records of a field, which may be none."""
        return self._histories.setdefault(field, History())

    def fields(self) -> set[str]:
        """The fields that have ever had a record here."""
        return set(self._histories)
