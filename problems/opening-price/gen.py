def gen(stage, rng):
    low = rng.randint(1, 6)
    middle = low + 10
    largest = rng.choice((1, 2, 4))

    def orders(centre):
        rows = []
        for _ in range(rng.choice((0, 1, 2, 3, 4, 5, 6))):
            rows.append([min(max(1, centre + rng.randint(-7, 7)), low + 20), 100 * rng.randint(1, largest)])
        return rows

    return {"args": [orders(middle + 2), orders(middle - 2), rng.randint(1, low + 25)]}


def large(stage, rng):
    def orders(centre):
        return [[min(max(1, int(rng.gauss(centre, 150_000_000))), 1_000_000_000), rng.randint(1, 1_000_000)] for _ in range(100_000)]

    return {"args": [orders(520_000_000), orders(480_000_000), 500_000_000]}
