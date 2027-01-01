def gen(stage, rng):
    length = rng.choice((10, 50, 100))
    spread = rng.choice((2, 5, 20))
    jumps = rng.choice((0, 0.1, 0.6))
    now, calls, ids = 0, [], []
    for _ in range(rng.randint(5, 30)):
        now += rng.choice((0, 0, 1, 3, 10, length // 2, length - 1, length) if rng.random() < jumps else (0, 1, 3))
        r = rng.random()
        if r < 0.5 or not ids:
            ids.append(f"t{len(ids) + 1}")
            calls.append(["onTrade", [ids[-1], now, 100 + rng.randint(0, spread), rng.randint(1, 9)]])
        elif r < 0.7:
            calls.append(["cancel", [rng.choice(ids[-5:]), now]])
        else:
            calls.append([rng.choice(("volume", "high", "low", "alerts")), [now]])
        if rng.random() < 0.3:
            calls.append(["high", [now]])
            calls.append(["low", [now]])
    for _ in range(12):
        now += rng.choice((0, 1, length // 5))
        calls += [[name, [now]] for name in ("high", "low")]
    for step in (0, length // 2, length // 2, length):
        now += step
        calls += [[name, [now]] for name in ("alerts", "volume", "high", "low")]
    return {"init": [length, rng.choice((5, 20, 60)), rng.choice((0, 1, 3, 10))], "calls": calls}


def large(stage, rng):
    calls, price = [], 10_000
    for i in range(60_000):
        price = max(1, price + rng.choice((-2, -1, 1, 2)))
        calls.append(["onTrade", [f"t{i}", i, price, rng.randint(1, 100)]])
        if i % 10_000 == 9_999:
            calls.append(["cancel", [f"t{i - rng.randint(0, 50 if i < 30_000 else 39_000)}", i]])
        calls.append(["alerts", [i]])
    return {"init": [40_000, 2_020_000, 400], "calls": calls}
