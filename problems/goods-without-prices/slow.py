# stage: 1
# Keeps the statements as links and searches for a way from one good to the other every time.
from collections import defaultdict
from fractions import Fraction


class SwapBook:
    def __init__(self):
        self.links = defaultdict(dict)  # good -> {other good: how many of the other one is worth}

    def learn(self, count_a, a, count_b, b):
        known, rate = self.search(a, b), Fraction(count_b, count_a)
        if known is not None:
            return known == rate
        self.links[a][b] = rate
        self.links[b][a] = 1 / rate
        return True

    def compare(self, a, b):
        rate = self.search(a, b)
        return [] if rate is None else [rate.denominator, rate.numerator]

    def search(self, a, b):
        if a not in self.links or b not in self.links:
            return None
        came_from = {a: None}
        waiting = [a]
        for good in waiting:
            if good == b:
                break
            for other in self.links[good]:
                if other not in came_from:
                    came_from[other] = good
                    waiting.append(other)
        if b not in came_from:
            return None
        rate = Fraction(1)
        while came_from[b] is not None:
            rate *= self.links[came_from[b]][b]
            b = came_from[b]
        return rate
