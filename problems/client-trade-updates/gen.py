def gen(stage, rng):
    names = ["ann", "bob", "cat", "dan"][: rng.randint(1, 4)]
    symbols = ["AB", "CD", "EF"][: rng.randint(1, 3)]
    calls = []
    for n in names:
        for s in symbols:
            if rng.random() < 0.75:
                calls.append(["subscribe", [n, s]])
    for _ in range(rng.randint(2, 28)):
        n, s, r = rng.choice(names), rng.choice(symbols), rng.random()
        if r < 0.6:
            calls.append(["onTrade", [s, rng.randint(100, 104), rng.choice(("X", "Y", "Z")), rng.randint(1, 9)]])
        elif r < 0.88:
            calls.append(["poll", [n, rng.randint(1, 3)]])
        elif r < 0.95:
            calls.append(["subscribe", [n, s]])
        else:
            calls.append(["unsubscribe", [n, s]])
    calls += [["poll", [n, 5]] for n in names]
    return {"init": [], "calls": calls}
