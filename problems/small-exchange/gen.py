def gen(stage, rng):
    if stage == 3 and rng.random() < 0.05:  # as many parts as an order may have
        side, other = rng.choice(("BS", "SB"))
        return {"init": [], "calls": [["submitPart", [1, side, 7, 1000, 1]], ["submit", [2, other, 7, rng.choice((999, 1000))]]]}
    base, width = rng.choice((100, 100, 999_999_990)), rng.choice((1, 3, 3, 6))
    unit = rng.choice((1, 1, 1, 100_000_000_000))  # some cases use very large sizes
    ids, last = rng.sample(range(1, 60), 41), rng.choice((60, 60, 60, 1_000_000_000_000))
    calls, prices = [], {}  # id -> last price
    for _ in range(rng.randint(2, 14 if rng.random() < 0.5 else 40)):
        price, size = base + rng.randint(1, width), rng.randint(1, 9) * unit
        side, r = rng.choice("BS"), rng.random()
        if r < 0.55 or not prices:
            id = last - ids[len(prices)]
            prices[id] = price
            if stage == 3 and rng.random() < 0.5:
                calls.append(["submitPart", [id, side, price, size, rng.randint(1, 4) * unit]])
            else:
                calls.append(["submit", [id, side, price, size]])
        elif stage == 1 or r < 0.70:
            calls.append(["cancel", [rng.choice([*prices, last])]])
        else:
            id = rng.choice([*prices, last])
            if id in prices and rng.random() < 0.6:
                price = prices[id]
            elif id in prices:
                prices[id] = price
            calls.append(["change", [id, price, size]])
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    # A very long line at one price. Orders far from its front keep moving to the back.
    calls, n = [], 50_000 if stage == 2 else 88_000
    for id in range(1, n + 1):
        calls.append(["submit", [id, "B", 500, 90]])
    line, sizes = list(range(1, n + 1)), dict.fromkeys(range(1, n + 1), 90)
    for k in range(30_000 if stage == 2 else 3_000):
        i = rng.randrange(len(line) // 2, len(line))
        id = line[i]
        line[i] = line[-1]
        if k % 2:
            line[-1] = id
            sizes[id] += 1
            calls.append(["change", [id, 500, sizes[id]]])
        else:
            line.pop()
            del sizes[id]
            calls.append(["cancel", [id]])
    first = n + 1
    if stage == 2:  # many prices on the other side, and new orders that each use up the best one
        m, size = 25_000, 600_000_000_000
        for id, price in enumerate(rng.sample(range(1_000, 900_000_000), m), first):
            calls.append(["submit", [id, "S", price, size]])
        for k in range(15_000):
            if k % 10 == 0:
                calls.append(["cancel", [rng.randrange(first, first + m)]])
            calls.append(["submit", [first + m + k, "B", 900_000_000, size]])
    else:  # one order takes the whole line, and the next one trades with many small parts
        for id in range(first, first + 20):
            calls.append(["submitPart", [id, "B", 500, 1_000, 1]])
        calls.append(["submit", [first + 20, "S", 500, sum(sizes.values())]])
        calls.append(["submit", [first + 21, "S", 500, 19_500]])
        calls.append(["cancel", [first + 19]])
    return {"init": [], "calls": calls}
