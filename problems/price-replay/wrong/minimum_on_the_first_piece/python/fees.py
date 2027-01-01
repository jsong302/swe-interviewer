from order import Order


class Fees:
    """What the broker charges."""

    def __init__(self, rate: int, minimum: int) -> None:
        self._rate = rate
        self._minimum = minimum

    def charge(self, order: Order, quantity: int) -> int:
        """Brings the fee of an order up to date after a trade, and returns what was added."""
        cost = self._rate * quantity
        added = max(self._minimum, cost) if order.fee == 0 else cost
        order.fee += added
        return added
