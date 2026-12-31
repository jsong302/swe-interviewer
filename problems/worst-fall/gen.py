def gen(stage, rng):
    second = rng.choice((0, 0, 3))
    step = rng.choice(((0, 0, 1), (0, 1, 2), (1, 5)))
    low, high = rng.choice(((100, 104), (100, 140), (1, 9)))
    mix = rng.choice((0.4, 0.6, 0.75))
    ids, calls, price = [], [], rng.randint(low, high)

    def ask():
        a, b = sorted((rng.randint(0, second + 2), rng.randint(0, second + 2)))
        if rng.random() < 0.3:
            a, b = 0, second
        calls.append(["worstFall", [a, b]])

    for _ in range(rng.randint(2, 35)):
        r = rng.random()
        if stage == 3 and ids and r < 0.25:
            id = rng.choice(ids) if rng.random() < 0.85 else 999
            fixed = rng.choice((low, high, rng.randint(low, high), high + 20))
            calls.append(["correct", [id, fixed]] if rng.random() < 0.5 else ["cancel", [id]])
            ask()
        elif rng.random() < mix:
            second += rng.choice(step)
            price = max(1, price + rng.randint(-6, 6)) if rng.random() < 0.7 else rng.randint(low, high)
            id = rng.choice((7, 40)) + 100 * len(ids)
            ids.append(id)
            calls.append(["onTrade", [id, second, price]])
        else:
            ask()
    ask()
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage < 2:
        return None
    trades, later, burst = (100000, 20000, 0) if stage == 2 else (60000, 16000, 30000)
    calls, second, price = [], 34200, 500000

    def ask():
        a, b = rng.randint(34200, 34200 + 2000), rng.randint(second - 2000, second)
        calls.append(["worstFall", [min(a, b), max(a, b)]])

    for i in range(trades):
        if i > burst and i % 3 == 0:
            second += 1
        price = max(1000, price + rng.randint(-50, 50))
        calls.append(["onTrade", [i, second, price]])
        if i % 1000 == 999:
            ask()
    for i in range(later):
        if stage == 3 and i % 2:
            id = rng.randrange(burst if i % 8 < 6 else trades)
            calls.append(["correct", [id, rng.randint(400000, 600000)]] if i % 4 == 1 else ["cancel", [id]])
        else:
            ask()
    return {"init": [], "calls": calls}
