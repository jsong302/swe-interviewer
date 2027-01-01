from order import Order


class Fees:
    """What the broker charges."""

    def __init__(self, rate: int, minimum: int) -> None:
        self._rate = rate
        self._minimum = minimum

    def charge(self, order: Order) -> int:
        """Brings the fee of an order up to date after a trade, and returns what was added."""
        added = max(self._minimum, self._rate * order.traded) - order.fee
        order.fee += added
        return added
