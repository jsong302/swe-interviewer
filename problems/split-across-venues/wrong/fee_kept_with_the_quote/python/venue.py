from __future__ import annotations

from dataclasses import dataclass, field

from fees import Fees
from side import Side


@dataclass
class Quote:
    price: int
    size: int
    fee: int


@dataclass(eq=False)
class Venue:
    """A place to trade, its terms and what it shows at the moment."""

    name: str
    fees: Fees
    lot: int
    quotes: dict[Side, Quote] = field(default_factory=dict)

    def whole_lots(self, quantity: int) -> int:
        """The part of a quantity that can be sent here."""
        return max(0, quantity) // self.lot * self.lot

    def take_off(self, side: Side, price: int, quantity: int) -> None:
        """Lowers the shown size after a fill."""
        quote = self.quotes.get(side)
        if quote is not None and quote.price == price:
            quote.size = max(0, quote.size - quantity)
