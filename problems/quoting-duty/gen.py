def period(rng, day, longest):
    start = rng.randrange(day)
    return [start, min(day, start + rng.randint(1, longest))]


def gen(stage, rng):
    day = 30
    bids, asks = ([period(rng, day, 15) + [rng.randint(1, 4)] for _ in range(rng.randint(0, 9))] for _ in range(2))
    halts = [period(rng, day, 5) for _ in range(rng.choice((0, 0, 1, 2, 3)))]
    if bids and rng.random() < 0.5:  # an order replaced at the very moment it ends
        end = bids[0][1]
        if end < day:
            bids.append([end, min(day, end + rng.randint(1, 10)), bids[0][2]])
    return {"args": [bids, asks, halts, rng.randint(1, 4), rng.randint(1, 8)]}


def large(stage, rng):
    day, n = 86_400_000, 50_000
    bids, asks = ([period(rng, day, 200_000) + [rng.randint(1, 10_000)] for _ in range(n)] for _ in range(2))
    halts = [period(rng, day, 500) for _ in range(n)]
    return {"args": [bids, asks, halts, 240_000, 700]}
