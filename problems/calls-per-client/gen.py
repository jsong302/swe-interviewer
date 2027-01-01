def gen(stage, rng):
    rate = rng.choice((1, 3, 7, 10, 10, 30, 70, 300, 999, 1000, 1500, 2500))
    burst = rng.choice((1, 1, 2, 3, 5))
    names = ["ann", "bob", "cy"][: rng.choice((1, 1, 2, 3))]
    period = 1000 / rate
    steady = max(1, round(period * rng.choice((0.1, 0.3, 0.5, 0.7, 0.99, 1, 1.3, 1.9))))
    last = 1_000_000_000_000
    now, calls = rng.choice((0, 5, last - 10_000)), []
    for _ in range(rng.randint(5, 45)):
        r = rng.random()
        if r < 0.7:
            now += steady
        elif r < 0.9:
            now += rng.randint(0, max(1, round(period)))
        elif r < 0.95:
            now += max(0, round(period * burst) + rng.choice((-1, 0, 1, 2)))
        elif r < 0.97:
            now += rng.choice((300_000, 1_000_000_000, 2**32, 100_000_000_000))
        now = min(now, last)
        r, name = rng.random(), rng.choice(names)
        if r < 0.75:
            calls.append(["allow", [name, now]])
        elif r < 0.93:
            calls.append(["waitMs", [name, now]])
        else:
            calls.append(["tidy", [now]])
    return {"init": [rate, burst], "calls": [*calls, ["tidy", [now]]]}


def large(stage, rng):
    return None
