def gen(stage, rng):
    length, slots = rng.choice((1, 5, 10, 1000)), rng.choice((1, 2, 3, 5, 8, 13))
    base, spread = rng.choice((5, 100, 999_990)), rng.choice((1, 4, 10))
    busy = rng.randrange(slots)  # many trades share one slot, so that orders inside it matter
    calls, ids, now = [], [], 0
    names = [i for i in range(1, 60)]
    if rng.random() < 0.1:  # large ids that end in the same bits as small ones
        names = [i + 2**32 * k for i in range(1, 9) for k in range(4)]
    end = length * slots
    for n in range(rng.randint(2, 14 if stage == 1 else 26)):
        r = rng.random()
        if r < 0.55:
            now = min(end - 1, now + rng.choice((0, 0, 1, length // 3, length)))
            time = now
            if stage > 1 and rng.random() < 0.6:
                time = busy * length + rng.randrange(length) if rng.random() < 0.7 else rng.randrange(end)
                time = time - time % max(1, length // 4)
            id = rng.choice([i for i in names if i not in ids])
            ids.append(id)
            calls.append(["onTrade", [id, time, max(1, base + rng.randint(-spread, spread)), rng.randint(1, 9)]])
        elif stage > 1 and r < 0.75:
            calls.append(["cancel", [rng.choice(ids) if ids and rng.random() < 0.9 else 60]])
        elif stage == 3 and r < 0.92:
            first = rng.randrange(slots)
            calls.append(["period", [first, rng.randint(first, slots - 1)]])
        else:
            calls.append(["bar", [rng.choice((busy, now // length, rng.randrange(slots)))]])
    calls.append(["bar", [busy if stage > 1 else now // length]])
    if stage == 3:
        calls.append(["period", [0, slots - 1]])
    return {"init": [length, slots], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    price = lambda: rng.randint(1, 1_000_000_000)  # noqa: E731
    far = 10**15  # ids can be large
    if stage == 2:
        # One slot holds all trades. The first, highest, last and lowest of those that are left are cancelled in turns.
        n = 36000
        start = 1_000_000_000
        trades = [[id, start + rng.randrange(1_000_000_000), price(), rng.randint(1, 1_000_000)] for id in range(n)]
        calls = [["onTrade", trade] for trade in trades]
        by_time, by_price = sorted(trades, key=lambda t: (t[1], t[0])), sorted(trades, key=lambda t: (t[2], t[0]))
        orders = [iter(by_time), iter(by_price[::-1]), iter(by_time[::-1]), iter(by_price)]
        gone = set()
        for i in range(24000):
            id = next(t[0] for t in orders[i % 4] if t[0] not in gone)
            gone.add(id)
            calls += [["cancel", [id]], ["bar", [1]]]
        for id in range(4000):  # late trades come in between
            calls += [["onTrade", [far - id, start + rng.randrange(1_000_000_000), price(), price()]], ["bar", [1]]]
        return {"init": [1_000_000_000, 3], "calls": calls}
    # Every slot has a trade, most questions cover nearly all slots, and a trade changes before each of them.
    slots = 20000
    calls = [["onTrade", [slot, 1000 * slot + slot % 1000, price(), 1_000_000_000]] for slot in rng.sample(range(slots), slots)]
    for i in range(22000):
        if i % 2:
            calls.append(["cancel", [rng.randrange(slots)]])
        else:
            calls.append(["onTrade", [far - i, rng.randrange(slots * 1000), price(), 7]])
        for _ in range(1 + i % 2):
            calls.append(["period", [rng.randrange(slots // 20), slots - 1 - rng.randrange(slots // 20)]])
    calls.append(["period", [0, slots - 1]])
    return {"init": [1000, slots], "calls": calls}
