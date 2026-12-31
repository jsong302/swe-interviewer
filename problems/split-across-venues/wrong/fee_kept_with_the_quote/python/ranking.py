from collections.abc import Iterable

from order import Order
from side import Side
from venue import Venue


def best_first(order: Order, venues: Iterable[Venue]) -> list[Venue]:
    """The venues within the order's limit, best price after fees first. Equal ones keep the order given."""
    side = order.side

    def money(venue: Venue) -> int:
        return side.after_fee(venue.quotes[side].price, venue.quotes[side].fee)

    usable = [v for v in venues if side in v.quotes and side.accepts(v.quotes[side].price, order.limit)]
    return sorted(usable, key=money, reverse=side is Side.SELL)
