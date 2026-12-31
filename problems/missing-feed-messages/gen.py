def gen(stage, rng):
    top, longest = rng.choice(((12, 4), (40, 8), (40, 30), (200, 25)))
    calls = []
    for _ in range(rng.randint(1, 15 if stage == 1 else 35)):
        r = rng.random()
        if r < 0.55:
            first = rng.randint(1, top)
            calls.append(["receive", [first, first + rng.randint(1, longest) - 1]])
        elif r < 0.65:
            calls.append(["nextNeeded", []])
        elif stage < 3 or r < 0.72:
            calls.append(["missing", []])
        elif r < 0.95:
            calls.append(["request", [rng.randint(1, rng.choice((3, 10, 60)))]])
        else:
            calls.append(["replayLost", []])
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    n = 24_000
    # Every second block of ten arrives first, so there are 24,000 separate holes.
    blocks = [["receive", [20 * k + 11, 20 * k + 20]] for k in range(n)]
    if stage == 2:
        rng.shuffle(blocks)
        calls = []
        for block in blocks:
            calls += [block, ["nextNeeded", []]]
        for k in rng.sample(range(n), n // 2):
            calls += [["receive", [20 * k + 1, 20 * k + 10]], ["nextNeeded", []]]
        # Then the exchange sends the whole morning again, many times over.
        calls += [["missing", []]] + [["receive", [1, 20 * n + k]] for k in range(1000)]
        return {"init": [], "calls": calls + [["missing", []]]}
    calls = blocks
    for k in range(n // 2):
        calls.append(["request", [rng.randint(5, 15)]])
        if k % 3 == 0:
            j = rng.randrange(n)
            calls.append(["receive", [20 * j + 1, 20 * j + 5]])
        if k % 5000 == 4999:
            calls.append(["replayLost", []])
    return {"init": [], "calls": calls}
