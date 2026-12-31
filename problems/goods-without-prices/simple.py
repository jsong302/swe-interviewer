from fractions import Fraction


class SwapBook:
    """Writes down the worth of every pair of goods, and fills in the whole table again after each new statement."""

    def __init__(self):
        self.worth = {}  # (a, b) -> how many of b one a is worth

    def learn(self, count_a, a, count_b, b):
        rate = Fraction(count_b, count_a)
        if (a, b) in self.worth:
            return self.worth[a, b] == rate
        self.worth.update({(a, b): rate, (b, a): 1 / rate, (a, a): Fraction(1), (b, b): Fraction(1)})
        goods = {good for pair in self.worth for good in pair}
        for middle in goods:
            for start in goods:
                for end in goods:
                    if (start, middle) in self.worth and (middle, end) in self.worth:
                        self.worth[start, end] = self.worth[start, middle] * self.worth[middle, end]
        return True

    def compare(self, a, b):
        if (a, b) not in self.worth:
            return []
        return [self.worth[a, b].denominator, self.worth[a, b].numerator]
