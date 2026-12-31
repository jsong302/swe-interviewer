def gen(stage, rng):
    names = list("ABCDE")
    calls, price, joined = [], rng.choice((20, 100)), 0

    def join():
        nonlocal joined
        calls.append(["join", [names[joined], rng.choice((1, 1, 2, 9))]])
        joined += 1

    for _ in range(rng.randint(1, 4)):
        join()
    for _ in range(rng.randint(1, 4)):
        r = rng.random()
        if r < 0.65:
            price += 1
            calls.append(["publish", [price]])
        elif r < 0.8 and joined < len(names):
            join()
        elif r < 0.9:
            calls.append(["count", []])
        else:
            calls.append(["emptyScreen", []])
    calls.append(["publish", [price + 1]])
    calls.append(["count", []])
    return {"init": [], "calls": calls}
