def gen(stage, rng):
    steps, limit = rng.choice((0, 1, 2, 4, 6, 8)), rng.randint(1, 4)
    targets, target = [], 0
    for _ in range(steps):
        if rng.random() < 0.6:
            target = rng.randint(-5, 5)
        targets.append(target)
    top = rng.choice((2, 6))
    buy = [rng.randint(0, top) for _ in range(steps)]
    sell = [rng.randint(0, top) for _ in range(steps)]
    return {"args": [targets, buy, sell, rng.choice((0, 1, 3, 8)), rng.randint(0, 5), limit]}


def large(stage, rng):
    steps, limit = 2_000, 400
    targets, target = [], 0
    for _ in range(steps):
        target = max(-1_000, min(1_000, target + rng.randint(-60, 60)))
        targets.append(target)
    buy = [rng.randint(0, 1_000) for _ in range(steps)]
    sell = [rng.randint(0, 1_000) for _ in range(steps)]
    return {"args": [targets, buy, sell, 20_000, 150, limit]}
