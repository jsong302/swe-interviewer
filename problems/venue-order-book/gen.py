def gen(stage, rng):
    base = rng.choice((0, 0, 1000, 999_999_000))
    width, firms = rng.choice((2, 5, 12)), "ABCD"[: rng.randint(1, 4)]
    calls, ids = [], 0
    for _ in range(rng.randint(1, 30 if stage == 1 else 60)):
        r, side = rng.random(), rng.choice("BS")
        if r < 0.40:
            ids += 1
            calls.append(["add", [ids, rng.choice(firms), side, base + rng.randint(1, width), rng.randint(1, 9) * 100]])
        elif r < 0.62:
            calls.append(["cancel", [rng.randint(1, ids + 1)]])
        elif r < 0.67:
            calls.append(["cancelFirm", [rng.choice("ABCD")]])
        elif stage < 3 or r < 0.77:
            calls.append(["best", [side]])
        else:
            calls.append(["bestWithout", [side, rng.choice("ABCDE")]])
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    calls, n = [], 45000 if stage == 2 else 30000
    if stage == 2:
        # Many prices, then cancels all over the book, with small firms leaving in between.
        prices = rng.sample(range(1, 1_000_000_000), n)
        for id, price in enumerate(prices, 1):
            calls.append(["add", [id, f"F{id % 30}", "B", price, 100]])
        gone = rng.sample(range(1, n + 1), 30000)
        for k, id in enumerate(gone):
            calls += [["cancel", [id]], ["best", ["B"]]]
            if k % 8 == 0:
                calls += [["add", [n + k + 1, "TINY", "B", rng.randint(1, 1_000_000_000), 100]], ["cancelFirm", ["TINY"]]]
        return {"init": [], "calls": calls}
    # One firm holds the best 30,000 prices alone; 39 others sit behind it.
    for id in range(1, n + 1):
        calls.append(["add", [id, "BIG", "S", 1000 + id, 100]])
    for f in range(39):
        calls.append(["add", [n + 1 + f, f"F{f}", "S", 1_000_000 + f % 7, 100]])
    id = n + 40
    for k in range(6000):
        calls += [["add", [id + k, f"F{k % 39}", "S", 1_000_000 - k, 100]], ["bestWithout", ["S", "BIG"]]]
        if k % 2:
            calls.append(["cancel", [id + k]])
    return {"init": [], "calls": calls}
