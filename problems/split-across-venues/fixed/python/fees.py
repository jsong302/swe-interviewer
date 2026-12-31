from bisect import bisect_right, insort


class Fees:
    """What a venue charges for each share, which depends on how many we have filled there."""

    def __init__(self, base: int) -> None:
        self._tiers = [(0, base)]  # (shares filled before it applies, fee), in order
        self._filled = 0

    def add_tier(self, volume: int, fee: int) -> bool:
        if any(start == volume for start, _ in self._tiers):
            return False
        insort(self._tiers, (volume, fee))
        return True

    def current(self) -> int:
        """The fee of the next share."""
        return self._tiers[self._tier()][1]

    def charge(self, quantity: int) -> int:
        """Counts a fill and returns the fee for all of it."""
        total, tier = 0, self._tier()
        while quantity > 0:
            _, fee = self._tiers[tier]
            tier += 1
            part = quantity
            if tier < len(self._tiers):
                part = min(quantity, self._tiers[tier][0] - self._filled)
            total += part * fee
            self._filled += part
            quantity -= part
        return total

    def _tier(self) -> int:
        return bisect_right(self._tiers, self._filled, key=lambda tier: tier[0]) - 1
