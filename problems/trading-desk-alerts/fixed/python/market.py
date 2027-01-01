from enum import StrEnum

from condition import Condition
from ladder import Ladder


class What(StrEnum):
    """The numbers that we follow for each symbol."""

    PRICE = "price"
    POSITION = "position"
    OPEN = "open"


class Market:
    """Prices, and the position and the open shares of the desk."""

    def __init__(self) -> None:
        self._ladders: dict[tuple[What, str], Ladder] = {}

    def ladder(self, what: What, symbol: str) -> Ladder:
        if (what, symbol) not in self._ladders:
            self._ladders[what, symbol] = Ladder(None if what is What.PRICE else 0)
        return self._ladders[what, symbol]

    def set(self, what: What, symbol: str, number: int | None) -> list[Condition]:
        """Takes the new number, or None if it is not known. Returns the conditions with another value."""
        return self.ladder(what, symbol).move_to(number)

    def add(self, what: What, symbol: str, shares: int) -> list[Condition]:
        ladder = self.ladder(what, symbol)
        return ladder.move_to((ladder.number or 0) + shares)
