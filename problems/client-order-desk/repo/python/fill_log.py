"""Recognises fills that the exchange sends again."""


class FillLog:
    def __init__(self) -> None:
        self._last: dict[str, int] = {}

    def is_new(self, order_id: str, number: int) -> bool:
        """Whether this fill has not been seen before. Remembers it."""
        if number <= self._last.get(order_id, 0):
            return False
        self._last[order_id] = number
        return True
