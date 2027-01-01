from collections.abc import Mapping

from condition import Condition
from form import Form
from group import Group
from level import Level
from market import Market, What
from opposite import Opposite


class Reader:
    """Reads the texts of conditions."""

    def __init__(self, market: Market, known: Mapping[str, Condition]) -> None:
        self._market = market
        self._known = known

    def read(self, text: str, number: int) -> Form | None:
        """Returns None if the condition with this number may not use one that the text names."""
        kind, *rest = text.split()
        if kind == "not":
            part = self._known[rest[0]]
            return Opposite(part) if part.number < number else None
        if kind in ("all", "any"):
            parts = [self._known[name] for name in rest if name in self._known and self._known[name].number < number]
            if len(parts) < len(rest):
                return None
            return Group(parts, decisive=kind == "any")
        symbol, direction, limit = rest
        return Level(self._market.ladder(What(kind), symbol), direction == "above", int(limit))
