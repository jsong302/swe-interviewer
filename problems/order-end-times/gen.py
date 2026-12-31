def gen(stage, rng):
    now, calls, ids = 0, [], []
    for _ in range(rng.randint(3, 30)):
        now += rng.choice((0, 0, 1, 5, 10, 30))
        r = rng.random()
        end = now + rng.choice((-5, 0, 1, 5, 10, 10, 20, 30, 50, 80, 120))
        if r < 0.32 or not ids:
            ids.append(f"o{len(ids) + 1}")
            calls.append(["place", [ids[-1], rng.randint(1, 9), end, now]])
        elif r < 0.6:
            calls.append(["amend", [rng.choice(ids), end, now]])
        elif r < 0.7:
            calls.append(["fill", [rng.choice(ids), rng.randint(1, 9), now]])
        elif r < 0.75:
            calls.append(["cancel", [rng.choice(ids), now]])
        elif r < 0.94:
            calls.append(["expire", [now]])
        else:
            calls.append(["openQuantity", []])
    for _ in range(4):
        now += rng.choice((10, 20, 40))
        calls.append(["expire", [now]])
    return {"init": [], "calls": calls + [["openQuantity", []]]}


def large(stage, rng):
    calls = [["place", [f"o{i}", 1, 100_000 + rng.randint(0, 50_000), 0]] for i in range(40_000)]
    for now in range(1, 10_001):
        if now % 5 == 0:
            end = now + rng.randint(1, 3_000) if now % 10 else 200_000 + now
            calls.append(["amend", [f"o{rng.randrange(40_000)}", end, now]])
        calls.append(["expire", [now]])
    return {"init": [], "calls": calls}
