from collections.abc import Mapping

from condition import Condition
from group import Group
from level import Level
from market import Market, What
from opposite import Opposite


class Reader:
    """Makes conditions from their texts."""

    def __init__(self, market: Market, known: Mapping[str, Condition]) -> None:
        self._market = market
        self._known = known

    def read(self, text: str) -> Condition | None:
        """Returns None if the text uses a condition that does not exist."""
        kind, *rest = text.split()
        if kind in ("all", "any", "not"):
            parts = [self._known[name] for name in rest if name in self._known]
            if len(parts) < len(rest):
                return None
            return Opposite(parts[0]) if kind == "not" else Group(parts, decisive=kind == "any")
        symbol, direction, limit = rest
        return Level(self._market, What(kind), symbol, direction == "above", int(limit))
