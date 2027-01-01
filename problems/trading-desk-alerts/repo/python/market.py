from enum import StrEnum


class What(StrEnum):
    """The numbers that we follow for each symbol."""

    PRICE = "price"
    POSITION = "position"
    OPEN = "open"


class Market:
    """Prices, and the position and the open shares of the desk."""

    def __init__(self) -> None:
        self._numbers: dict[tuple[What, str], int] = {}

    def number(self, what: What, symbol: str) -> int | None:
        """None for a price that we do not know."""
        return self._numbers.get((what, symbol), None if what is What.PRICE else 0)

    def set(self, what: What, symbol: str, number: int) -> None:
        self._numbers[what, symbol] = number

    def forget(self, what: What, symbol: str) -> None:
        self._numbers.pop((what, symbol), None)
