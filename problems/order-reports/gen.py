from itertools import count


def life(stage, rng, ids, trades, unit):
    """What really happens to one order, in the right order."""
    id, size, done = next(ids), rng.randint(1, 9), 0
    known = [id]  # a report may still name an older id
    out = [["accepted", [id, size * unit]]]
    for _ in range(rng.randint(0, 6)):
        r = rng.random()
        if r < 0.55:
            part = rng.choice((1, 2, size - done, rng.randint(1, size - done)))
            part = min(part, size - done)
            out.append(["filled", [rng.choice((id, rng.choice(known))), next(trades), part * unit]])
            done += part
        elif r < 0.85 and stage == 3:
            old, id, size = id, next(ids), rng.randint(1, 12)
            known.append(id)
            out.append(["replaced", [old, id, size * unit]])
        elif r > 0.9:
            out.append(["cancelled", [rng.choice((id, rng.choice(known)))]])
            break
        if done >= size:
            break
    return out


def gen(stage, rng):
    top = rng.choice((40, 40, 1_000_000_000))
    pool = rng.sample(range(top - 39, top + 1), 40)
    ids, trades, unit = iter(pool), iter(rng.sample(range(top - 39, top + 1), 40)), rng.choice((1, 1, 100, 80_000_000_000))
    lives = [life(stage, rng, ids, trades, unit) for _ in range(rng.choice((1, 1, 2, 3)))]
    reports = []
    while any(lives):
        reports.append(rng.choice([x for x in lives if x]).pop(0))
    if stage > 1:
        reports += [r for r in reports if rng.random() < 0.3]
        far = rng.choice((2, 5, 50))  # how late a report may be
        order = sorted(range(len(reports)), key=lambda i: i + rng.uniform(0, far))
        reports = [reports[i] for i in order]
    used = {r[1][0] for r in reports} | {r[1][1] for r in reports if r[0] == "replaced"}
    known = [*sorted(used), next(ids)]  # and one that no report ever names
    calls = []
    for r in reports:
        calls.append(r)
        for ask in ("status", "amounts"):
            if rng.random() < 0.5:
                calls.append([ask, [rng.choice([rng.choice(known), r[1][0]])]])
    calls.append(["amounts", [rng.choice(known)]])
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage < 3:
        return None
    top, trades = 1_000_000_000_000, count(1)
    calls = [["accepted", [1, top]]]
    # One order that is replaced all day. Its first ids stay in use.
    n = 20_000
    for id in range(1, n):
        calls.append(["replaced", [id, id + 1, top - id]])
        calls.append(["filled", [rng.randint(1, id + 1), next(trades), 2_000_000]])
        if id % 2:
            calls.append([rng.choice(("status", "amounts")), [rng.choice((1, rng.randint(1, id)))]])
    # A second one, whose reports arrive in the wrong order.
    first, m = n + 1, 8_000
    for id in range(n + m, first, -1):
        calls.append(["filled", [id, next(trades), 3]])
        calls.append(["replaced", [id - 1, id, 50_000]])
        if id % 3 == 0:
            calls.append(["amounts", [rng.randint(id - 1, n + m)]])
    calls += [["accepted", [first, 7]], ["status", [first]], ["amounts", [first]]]
    # A third one with 50,000 ids, each smaller than the one before. Nobody asks until the end.
    low, high = 100_001, 150_000
    for id in range(high, low, -1):
        calls.append(["replaced", [id, id - 1, 9]])
    calls += [["filled", [high, next(trades), 4]], ["amounts", [low]]]
    calls += [["amounts", [rng.randint(low, high)]] for _ in range(1_000)]
    return {"init": [], "calls": calls}
