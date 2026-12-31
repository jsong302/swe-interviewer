from __future__ import annotations

from children import Children
from fees import Fees
from ledger import Ledger
from order import Order
from ranking import best_first
from side import Side
from venue import Quote, Venue


class Router:
    """Splits orders across venues and tracks what became of them."""

    def __init__(self) -> None:
        self._venues: dict[str, Venue] = {}
        self._orders: dict[str, Order] = {}
        self._children = Children()
        self._ledger = Ledger()

    def addVenue(self, name: str, fee: int, lot: int) -> bool:
        if name in self._venues:
            return False
        self._venues[name] = Venue(name, Fees(fee), lot)
        return True

    def addTier(self, venue: str, volume: int, fee: int) -> bool:
        return venue in self._venues and self._venues[venue].fees.add_tier(volume, fee)

    def quote(self, venue: str, side: str, price: int, size: int) -> None:
        found = self._venues.get(venue)
        if found is not None:
            found.quotes[Side(side)] = Quote(price, size, found.fees.current())

    def submit(self, order: str, side: str, quantity: int, limit: int) -> list[str]:
        if order in self._orders:
            return []
        self._orders[order] = Order(order, Side(side), quantity, limit)
        return self.route(order)

    def route(self, order: str) -> list[str]:
        found = self._orders.get(order)
        if found is None:
            return []
        sent = []
        for venue in best_first(found, self._venues.values()):
            quote = venue.quotes[found.side]
            available = quote.size - self._children.open_at(venue, found.side, quote.price)
            quantity = venue.whole_lots(min(self._not_sent(found), available))
            if quantity > 0:
                sent.append(str(self._children.send(found, venue, quantity, quote.price)))
        return sent

    def fill(self, child: int, fillId: str, quantity: int) -> bool:
        found = self._children.find(child)
        if found is None or quantity > found.open or not self._ledger.record(found, fillId, quantity):
            return False
        self._children.fill(found, quantity)
        found.venue.take_off(found.order.side, found.price, quantity)
        return True

    def done(self, child: int, total: int) -> bool:
        found = self._children.find(child)
        return found is not None and self._children.finish(found, total)

    def status(self, order: str) -> list[int]:
        found = self._orders.get(order)
        if found is None:
            return [0, 0, 0, 0]
        filled, still_open = self._ledger.filled(found), self._children.open_for(found)
        return [filled, still_open, found.quantity - filled - still_open, self._ledger.money(found)]

    def _not_sent(self, order: Order) -> int:
        return order.quantity - self._ledger.filled(order) - self._children.open_for(order)
