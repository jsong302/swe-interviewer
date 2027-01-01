NAMES = ("AB", "CD", "EF", "G H")


def gen(stage, rng):
    n = rng.randint(1, 3)
    calls, baskets = [], 1
    for _ in range(rng.randint(2, 5)):
        what, at, lots = rng.choice(("with", "build", "screen", "read")), rng.randrange(n), rng.randint(1, 20)
        if what == "with":
            calls.append(["with", [rng.randrange(baskets), at, lots]])
            baskets += 1
        elif what == "build":
            calls.append(["build", [at, rng.choice(NAMES), lots]])
        elif what == "read":
            calls.append(["read", [rng.randrange(baskets)]])
        else:
            calls.append(["screen", [rng.randrange(baskets), at, rng.choice(NAMES), lots]])
    calls.append(["show", []])
    return {"init": [rng.sample(NAMES, n), [rng.randint(1, 20) for _ in range(n)]], "calls": calls}
