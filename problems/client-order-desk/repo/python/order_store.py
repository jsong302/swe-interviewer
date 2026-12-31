"""All orders of the day, in the order the exchange holds them."""

from order import Order, State


class OrderStore:
    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def add(self, order: Order) -> None:
        self._orders[order.id] = order

    def get(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

    def working(self, client: str) -> list[Order]:
        """The client's orders that are working at the exchange."""
        return [o for o in self._orders.values() if o.client == client and o.state is State.WORKING]
