def gen(stage, rng):
    attempts, first_wait = rng.choice((1, 2, 2, 3, 4)), rng.choice((1, 10, 50, 100))
    pause = rng.choice((10, 50, 200, 300, 1000))
    outages, t = [], 0
    for _ in range(rng.choice((0, 1, 1, 1, 2, 3))):
        start = t + rng.choice((0, 10, 100, 250))
        t = start + rng.choice((10, 50, 100, 400, 1000))
        outages.append([start, t])
    calls, at = [], 0
    step = rng.choice(((0, 10, 50), (10, 50, 100, 200), (50, 300, 1000)))
    for _ in range(rng.randint(3, 20)):
        at += rng.choice(step)
        calls.append(["price", [at, rng.choice((0, 9, 10, 500, 1999, 20_000, 20_001))]])
        if rng.random() < 0.1:
            calls.append(["asked", []])
    for _ in range(2):
        at += rng.choice((pause, pause + 1, 500))
        calls.append(["price", [at, 1000]])
    return {"init": [attempts, first_wait, rng.randint(1, 4), pause, outages], "calls": calls + [["asked", []]]}


def large(stage, rng):
    return None
