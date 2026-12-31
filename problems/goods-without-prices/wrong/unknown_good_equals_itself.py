# stage: 1
# A good that nobody mentioned is still compared with itself.
from math import gcd


def chain(first, second):
    """x of A are worth y of M, and x of M are worth y of B. The same for A and B, in lowest terms."""
    x, y = first[0] * second[0], first[1] * second[1]
    d = gcd(x, y)
    return x // d, y // d


class SwapBook:
    def __init__(self):
        self._group = {}  # good -> list of all goods it can be compared with, itself included
        self._rate = {}  # good -> (x, y): x of it are worth y of its group's yardstick

    def learn(self, count_a, a, count_b, b):
        for good in (a, b):
            if good not in self._group:
                self._group[good] = [good]
                self._rate[good] = (1, 1)
        if self._group[a] is self._group[b]:
            x, y = self._between(a, b)
            return count_a * y == count_b * x

        if len(self._group[a]) < len(self._group[b]):
            count_a, a, count_b, b = count_b, b, count_a, a
        # The smaller group, b's, takes over the yardstick of a's group: old yardstick -> b -> a -> new yardstick.
        x, y = self._rate[b]
        old_to_new = chain(chain((y, x), (count_b, count_a)), self._rate[a])
        group = self._group[a]
        for good in self._group[b]:
            self._rate[good] = chain(self._rate[good], old_to_new)
            self._group[good] = group
            group.append(good)
        return True

    def compare(self, a, b):
        if a == b:
            return [1, 1]
        if a not in self._group or b not in self._group or self._group[a] is not self._group[b]:
            return []
        return list(self._between(a, b))

    def _between(self, a, b):
        x, y = self._rate[b]
        return chain(self._rate[a], (y, x))
