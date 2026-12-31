def gen(stage, rng):
    ids = ["A" + str(i) for i in range(1, rng.choice((4, 9)))]
    symbols = ["ABC", "XYZ", "QRS"][: rng.randint(1, 3)]
    reads = rng.choice((0.1, 0.25))
    calls = []
    for _ in range(rng.randint(3, 35)):
        r, id, symbol = rng.random(), rng.choice(ids), rng.choice(symbols)
        if r < 0.4:
            calls.append(["add", [id, symbol, rng.randint(1, 9), rng.randint(1, 20)]])
        elif r < 0.58:
            calls.append(["cancel", [id]])
        elif r < 0.75:
            calls.append(["fill", [id, rng.randint(1, 9)]])
        elif r < 0.75 + reads / 2:
            calls.append(["exposure", [symbol]])
        elif r < 0.75 + reads:
            calls.append(["orders", [symbol]])
        else:
            calls.append(["symbolOf", [id]])
    for symbol in symbols:
        calls += [["exposure", [symbol]], ["orders", [symbol]]]
    return {"init": [rng.choice((1, 2, 3, 8))], "calls": calls}


def large(stage, rng):
    return None
