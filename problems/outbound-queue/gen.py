def gen(stage, rng):
    now, calls = 0, []
    adds = rng.choice((0.4, 0.55, 0.7))
    for _ in range(rng.randint(3, 40)):
        now += rng.choice((0, 0, 1, 10, 40, 99, 100, 101))
        r, id = rng.random(), "M" + str(rng.randint(1, 12))
        if r < adds:
            calls.append(["add", [id, rng.randint(0, 2), now]])
        elif r < adds + 0.08:
            calls.append(["withdraw", [id]])
        elif r < adds + 0.13:
            calls.append(["oldestWait", [now]])
        else:
            calls.append(["next", [now]])
    return {"init": [rng.choice((0, 50, 100, 200))], "calls": calls}


def large(stage, rng):
    return None
