def gen(stage, rng):
    t, calls = 0, []
    for _ in range(rng.randint(1, 25)):
        t += rng.choice((0, 1, 100, 499, 500, 501))
        s, r = rng.choice("ABCDE"), rng.random()
        if stage == 3 and r < 0.2:
            calls.append(["remove", [s]])
        elif r < 0.65:
            calls.append(["onQuote", [s, t]])
        else:
            calls.append(["stale", [t]])
    return {"init": [500], "calls": calls}


def large(stage, rng):
    if stage < 2:
        return None
    calls = [["onQuote", [f"S{i}", 1000]] for i in range(20000)]
    return {"init": [500], "calls": calls + [["stale", [1100]] for _ in range(5000)]}
