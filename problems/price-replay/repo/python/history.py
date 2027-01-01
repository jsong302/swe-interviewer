class History:
    """What the strategy owned at the start and after every bar."""

    def __init__(self, start: int) -> None:
        self._totals = [start]

    def add(self, total: int) -> None:
        self._totals.append(total)

    def deepest_fall(self) -> int:
        """The most that was ever lost since an earlier high."""
        highest, deepest = self._totals[0], 0
        for total in self._totals:
            highest = max(highest, total)
            deepest = max(deepest, highest - total)
        return deepest
