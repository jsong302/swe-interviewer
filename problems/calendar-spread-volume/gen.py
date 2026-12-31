def gen(stage, rng):
    spreads = [("X", 3, 6), ("X", 6, 9), ("Y", 3, 6), ("X", 3, 9), ("Y", 6, 12)]
    rng.shuffle(spreads)
    spreads = spreads[: rng.randint(2, 4)]
    calls = []
    for _ in range(rng.randint(2, 7)):
        spread = list(rng.choice(spreads))
        if rng.random() < 0.7:
            calls.append(["trade", [*spread, rng.randint(1, 50)]])
        else:
            calls.append(["volume", spread])
    calls.append(["volume", list(rng.choice(spreads))])
    calls.append(["report", []])
    return {"init": [], "calls": calls}
