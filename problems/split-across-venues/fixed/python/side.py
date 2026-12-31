from enum import StrEnum


class Side(StrEnum):
    """The side of our own order."""

    BUY = "buy"
    SELL = "sell"

    def accepts(self, price: int, limit: int) -> bool:
        return price <= limit if self is Side.BUY else price >= limit

    def after_fee(self, cents: int, fee: int) -> int:
        """What shares worth this many cents cost a buyer, or bring a seller, in hundredths of a cent."""
        return cents * 100 + (fee if self is Side.BUY else -fee)
