def gen(stage, rng):
    calls, now = [], rng.randint(1, 5)
    for i in range(rng.randint(2, 6)):
        calls.append(["add", [i + 1, now + rng.randint(0, 6), rng.choice((0, 0, 1, 2, 5, 10))]])
    for _ in range(rng.randint(1, 2)):
        now += rng.randint(1, 6)
        calls += [["expire", [now]], ["list", []]]
    return {"init": [], "calls": calls}
