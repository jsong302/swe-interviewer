def gen(stage, rng):
    window = rng.choice((1, 10, 100))
    unit = rng.choice((1, 1, 1_000_000_000))
    trader_limit = rng.randint(5, 25)
    firm_limit = rng.randint(5, 60)
    steps = (0, 0, 0, 1, 2, window // 3, window // 3, window - 1, window, window + 1)
    now, calls = rng.choice((0, 0, 1_800_000_000_000)), []
    for _ in range(rng.randint(1, 20 if stage == 1 else 50)):
        now += rng.choice(steps)
        who = rng.choice("ABC")
        value = (rng.randint(1, 30) if rng.random() < 0.15 else rng.randint(1, 8)) * unit
        ask = stage == 3 and rng.random() < 0.4
        calls.append(["earliest" if ask else "submit", [now, who, value]])
    return {"init": [window, trader_limit * unit, firm_limit * unit], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    if stage == 2:
        # About 20,000 orders count at any moment; the firm's limit refuses a few of them.
        window, n = 20_000, 40_000
        calls = [["submit", [t, f"T{rng.randrange(2000)}", rng.randint(1, 1000)]] for t in range(n)]
        return {"init": [window, 100_000, 10_000_000], "calls": calls}
    # The limit is reached, and every question needs a large part of the window to pass first.
    n = 80_000
    calls = [["submit", [t, f"T{rng.randrange(20)}", 1000]] for t in range(n)]
    for k in range(16_000):
        who = f"T{rng.randrange(20)}"
        calls.append(["earliest", [n + k // 1000, who, 1000 * rng.randint(30_000, 75_000)]])
        if k % 2:
            calls.append(["submit", [n + k // 1000, who, rng.randint(1, 1000)]])
    return {"init": [n * 4, 80_000_000, 80_000_000], "calls": calls}
