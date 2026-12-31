SECOND = 1_000_000_000


def gen(stage, rng):
    n = rng.randint(2, 5)
    numbers = rng.sample(range(1, 10), n)
    wild = rng.choice(((-300, 0, 250), (-2_000_000_000, -300, 1_900_000_000), (0,)))
    times = rng.choice(((1, 2, 5), (SECOND, SECOND + 1, 4 * SECOND, 6 * SECOND), (3, 3, 7 * SECOND)))
    return {"args": [numbers, [rng.choice(wild) for _ in range(n)], [rng.choice(times) for _ in range(n)]]}
