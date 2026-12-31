from fractions import Fraction

MOST = 1_000_000_000
HALF_WAY = 31_622  # its square is just below MOST
NAMES = ["apple", "bean", "corn", "date", "egg", "fig", "goat", "hen"]


def value(top, rng):
    """Of any two values that are made with the same `top`, neither side of the ratio is above MOST."""
    return Fraction(rng.randint(1, top[0]), rng.randint(1, top[1]))


def other_ratio(x, y, rng):
    """A ratio that is not x : y. Half the time it is so close that the two products differ by 1."""
    if y == 1 or rng.random() < 0.5:
        return (x, y + 1) if y < MOST else (x, y - 1)
    near_y = pow(x, -1, y)
    near_x = (x * near_y - 1) // y
    return (near_x, near_y) if near_x else (x, y - 1)


class Market:
    """Every good has a hidden value. Statements agree with it, unless they are meant to be refused."""

    def __init__(self, values, rng):
        self.values, self.rng = values, rng
        self.group = {name: [name] for name in values}

    def learn(self, a, b, lie=False):
        rng, ratio = self.rng, self.values[b] / self.values[a]
        count_a, count_b = ratio.numerator, ratio.denominator
        if lie and self.group[a] is self.group[b]:
            count_a, count_b = other_ratio(count_a, count_b, rng)
        times = rng.randint(1, min(3, MOST // max(count_a, count_b)))
        count_a, count_b = count_a * times, count_b * times
        if self.group[a] is not self.group[b]:
            small, large = sorted((self.group[a], self.group[b]), key=len)
            large += small
            for name in small:
                self.group[name] = large
        return ["learn", [count_a, a, count_b, b]]


def gen(stage, rng):
    names = rng.sample(NAMES, rng.randint(2, 6))
    top = rng.choice(((4, 1), (12, 1), (12, 1), (6, 6), (MOST, 1), (1, MOST), (HALF_WAY, HALF_WAY)))
    market = Market({name: value(top, rng) for name in names}, rng)
    calls = []
    for _ in range(rng.choice((3, 6, 10, 15))):
        if rng.random() < 0.5:
            calls.append(market.learn(*rng.sample(names, 2), lie=rng.random() < 0.4))
        else:
            calls.append(["compare", [rng.choice(names), rng.choice(names)]])
    return {"init": [], "calls": calls}


def name_of(i):
    letters = ""
    for _ in range(4):
        i, letter = divmod(i, 26)
        letters += chr(97 + letter)
    return letters


def large(stage, rng):
    goods = 30_000
    names = [name_of(i) for i in rng.sample(range(26**4), goods + 1)]
    unknown = names.pop()
    values = {name: value((HALF_WAY, HALF_WAY), rng) for name in names}
    values[names[0]], values[names[-1]] = Fraction(1, HALF_WAY), Fraction(HALF_WAY)
    market = Market(values, rng)
    # One long chain. Its first half is told from one end to the other, the rest in any order.
    # The first two runs keep one direction each, and nobody asks before a run is complete.
    run = 2_500
    half = goods // 2
    order = list(range(half, goods - 1))
    rng.shuffle(order)
    calls = []
    for i in [*range(half), *order]:
        a, b = names[i], names[i + 1]
        forwards = i < run if i < 2 * run else rng.random() < 0.5
        calls.append(market.learn(a, b) if forwards else market.learn(b, a))
        if i < 2 * run:
            if i % run == run - 1:
                calls.append(["compare", [names[i + 1 - run], b]])
        elif rng.random() < 0.3:
            calls.append(["compare", [names[rng.randrange(i + 1)], a]])
    calls.append(["compare", [names[0], names[-1]]])
    while len(calls) < 64_000:
        a, b = rng.sample(names, 2)
        if rng.random() < 0.1:
            calls.append(market.learn(a, b, lie=rng.random() < 0.5))
        else:
            calls.append(["compare", [a, b]])
    # Many small groups, so that there are more goods than calls.
    calls += [["learn", [1, name_of(i) + "a", 1, name_of(i) + "b"]] for i in range(35_500)]
    calls += [["compare", [unknown, unknown]], ["compare", [names[0], unknown]]]
    return {"init": [], "calls": calls}
