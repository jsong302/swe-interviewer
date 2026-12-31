# stage: 1
# Compares decimal rates with a small tolerance, and turns them back into whole numbers at the end.
from fractions import Fraction


class SwapBook:
    def __init__(self):
        self.group, self.value = {}, {}

    def learn(self, count_a, a, count_b, b):
        for good in (a, b):
            self.group.setdefault(good, [good])
            self.value.setdefault(good, 1.0)
        wanted = self.value[b] * count_b / count_a  # what `a` should be worth
        if self.group[a] is self.group[b]:
            return abs(self.value[a] / wanted - 1) < 1e-9
        change = wanted / self.value[a]
        for good in self.group[a]:
            self.value[good] *= change
            self.group[b].append(good)
            self.group[good] = self.group[b]
        return True

    def compare(self, a, b):
        if a not in self.group or self.group[a] is not self.group.get(b):
            return []
        rate = Fraction(self.value[a] / self.value[b]).limit_denominator(1_000_000_000)
        return [rate.denominator, rate.numerator]
