"""All orders of the day, in the order the exchange holds them."""

from collections import defaultdict

from order import Order, State


class OrderStore:
    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}
        self._live: defaultdict[str, dict[str, Order]] = defaultdict(dict)  # client, order id

    def add(self, order: Order) -> None:
        self._orders[order.id] = order
        self._live[order.client][order.id] = order

    def get(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

    def finished(self, order: Order) -> None:
        self._live[order.client].pop(order.id, None)

    def move_to_back(self, order: Order) -> None:
        queue = self._live[order.client]
        queue[order.id] = queue.pop(order.id)

    def live(self, client: str) -> list[Order]:
        """Orders that may still be filled."""
        return list(self._live[client].values())

    def working(self, client: str) -> list[Order]:
        """The client's orders that are working at the exchange."""
        return [o for o in self._live[client].values() if o.state is State.WORKING]
