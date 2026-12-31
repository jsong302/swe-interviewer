def gen(stage, rng):
    capacity = rng.choice((1, 2, 3, 3, 4, 5, 6, 7))
    price = rng.randint(95, 105)
    calls = [["push", [price]]]
    for _ in range(rng.randint(5, 14)):
        what = rng.choice(("push", "push", "push", "push", "pop", "pop", "ago", "ago", "size"))
        if what == "push":
            price += rng.choice((-2, -1, 1, 2, 3))
            calls.append(["push", [price]])
        elif what == "ago":
            calls.append(["ago", [rng.randint(0, min(capacity, 3))]])
        else:
            calls.append([what, []])
    return {"init": [capacity], "calls": calls}
