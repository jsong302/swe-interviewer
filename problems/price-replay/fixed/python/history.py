class History:
    """What the strategy owned at the start and after every bar."""

    def __init__(self, start: int) -> None:
        self._highest = start
        self._deepest = 0

    def add(self, total: int) -> None:
        self._highest = max(self._highest, total)
        self._deepest = max(self._deepest, self._highest - total)

    def deepest_fall(self) -> int:
        """The most that was ever lost since an earlier high."""
        return self._deepest
