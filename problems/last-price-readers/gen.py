def gen(stage, rng):
    capacity = rng.randint(1, 4)
    calls, price = [], rng.choice((1, 20, 100))

    def add(n):
        nonlocal price
        for _ in range(n):
            price += rng.choice((-1, 0, 1, 2))
            calls.append(["add", [None if rng.random() < 0.15 else price]])

    add(rng.randint(0, capacity + 2))
    if rng.random() < 0.3:
        calls.append(["all", []])
        add(rng.randint(1, 2))
    readers = [1, 2][: rng.randint(1, 2)]
    calls += [["open", [r]] for r in readers]
    for _ in range(rng.randint(2, 6)):
        calls.append([rng.choice(("next", "next", "hasNext")), [rng.choice(readers)]])
    if rng.random() < 0.5:
        calls.append(["all", []])
    return {"init": [capacity], "calls": calls}
