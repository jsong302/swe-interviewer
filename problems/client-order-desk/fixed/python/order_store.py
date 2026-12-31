"""All orders of the day, in the order the exchange holds them."""

from collections import defaultdict

from order import Order


class OrderStore:
    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}
        self._working: defaultdict[str, dict[str, Order]] = defaultdict(dict)  # client, order id

    def add(self, order: Order) -> None:
        self._orders[order.id] = order
        self._working[order.client][order.id] = order

    def get(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

    def not_working(self, order: Order) -> None:
        """Call this when an order leaves the working state. It can still be found by id."""
        self._working[order.client].pop(order.id, None)

    def move_to_back(self, order: Order) -> None:
        queue = self._working[order.client]
        queue[order.id] = queue.pop(order.id)

    def working(self, client: str) -> list[Order]:
        """The client's orders that are working at the exchange."""
        return list(self._working[client].values())
