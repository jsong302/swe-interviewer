"""Recognises fills that the exchange sends again."""


class FillLog:
    def __init__(self) -> None:
        self._previous: dict[str, int] = {}

    def is_new(self, order_id: str, number: int) -> bool:
        """Whether this fill has not been seen before. Remembers it."""
        if self._previous.get(order_id) == number:
            return False
        self._previous[order_id] = number
        return True
