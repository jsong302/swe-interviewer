def gen(stage, rng):
    n, most = rng.randint(1, 6), rng.choice((4, 12, 30))
    sizes = [rng.randint(1, most) for _ in range(n)]
    arrivals = sorted(rng.randint(0, 12) for _ in range(n)) if rng.random() < 0.7 else [0] * n
    now = 0
    rate = rng.randint(1, max(sizes))
    for size, arrival in zip(sizes, arrivals):  # a deadline close to what some rate needs
        now = max(now, arrival) + -(-size // rate)
    return {"args": [sizes, arrivals, max(1, now + rng.choice((-3, -1, 0, 0, 0, 1)))]}


def large(stage, rng):
    # The last two batches are equal and share five minutes, so each gets two and one minute is lost.
    n, deadline = 50_000, 1_000_000_000_000
    last = rng.randint(1_900_000_000, 1_999_999_999)
    sizes = [2_000_000_000] + [rng.randint(1, 2_000_000_000) for _ in range(n - 3)] + [last, last]
    arrivals = sorted(rng.randrange(deadline // 2) for _ in range(n - 2)) + [deadline - 5] * 2
    return {"args": [sizes, arrivals, deadline]}
