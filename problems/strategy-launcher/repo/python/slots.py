class Slots:
    """Limits how many strategies are starting at once."""

    def __init__(self, limit: int) -> None:
        self._limit = limit
        self._taken = 0

    def has_free(self) -> bool:
        return self._taken < self._limit

    def take(self) -> None:
        self._taken += 1

    def give_back(self) -> None:
        self._taken -= 1
