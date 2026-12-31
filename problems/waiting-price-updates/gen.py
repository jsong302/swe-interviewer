def gen(stage, rng):
    capacity = rng.choice((1, 2, 3, 3, 4, 5, 6, 7, 7, 20))
    price = rng.choice((-1000, 100, 100, 100, 5_000_000_000))
    calls = [["push", [price]]]
    for _ in range(rng.choice((5, 8, 12, 60))):
        what = rng.choice(("push", "push", "push", "push", "pop", "pop", "ago", "ago", "size"))
        if what == "push":
            price += rng.choice((-2, -1, 1, 2, 3))
            calls.append(["push", [price]])
        elif what == "ago":
            calls.append(["ago", [rng.randint(0, rng.choice((min(capacity, 3), capacity, capacity + 3)))]])
        else:
            calls.append([what, []])
    return {"init": [capacity], "calls": calls}
