from fractions import Fraction


class CallLimiter:
    """Keeps the time of every allowed call, and works the allowance out from the first one again."""

    def __init__(self, per_second, burst):
        self.rate, self.burst = Fraction(per_second, 1000), Fraction(burst)
        self.calls = {}  # client -> times of its allowed calls

    def _left(self, name, now):
        left, before = self.burst, None
        for t in self.calls.get(name, []):
            if before is not None:
                left = min(self.burst, left + (t - before) * self.rate)
            left, before = left - 1, t
        return left if before is None else min(self.burst, left + (now - before) * self.rate)

    def allow(self, name, now):
        fine = self._left(name, now) >= 1
        if fine:
            self.calls.setdefault(name, []).append(now)
        return fine

    def waitMs(self, name, now):
        wait = 0
        while self._left(name, now + wait) < 1:
            wait += 1
        return wait

    def tidy(self, now):
        return sum(self._left(name, now) < self.burst for name in self.calls)
