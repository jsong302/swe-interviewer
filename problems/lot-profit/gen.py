def gen(stage, rng):
    base = rng.choice((5, 100, 2500))
    spread = rng.choice((2, 4, 40)) if base > 5 else 3
    lean = rng.choice((0.3, 0.5, 0.7))
    most = rng.choice((3, 12))
    calls = []
    for _ in range(rng.randint(2, 30)):
        price, r = base + rng.randint(-spread, spread), rng.random()
        if stage == 3 and r < 0.25:
            calls.append(["closeWorst", [rng.randint(1, most), price]])
        elif r < 0.45:
            calls.append(["openProfit", [price]])
        else:
            size = rng.randint(1, most)
            calls.append(["fill", [size if rng.random() < lean else -size, price]])
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage < 2:
        return None
    lots, later = 40000, 40000
    calls = [["fill", [rng.randint(5, 9), rng.randint(9000, 11000)]] for _ in range(lots)]
    for i in range(later):
        price = rng.randint(9000, 11000)
        if stage == 3 and i % 2:
            calls.append(["closeWorst", [rng.randint(1, 9), price]])
        elif i % 10 == 0:
            calls.append(["fill", [-rng.randint(1, 9), price]])
        else:
            calls.append(["openProfit", [price]])
    calls.append(["fill", [-10 * lots, 10000]])  # closes everything and turns short
    calls.append(["openProfit", [9990]])
    return {"init": [], "calls": calls}
