CHANNELS = {"X": ("ACME", "BOLT", "CORK"), "Y": ("DUNE", "ECHO")}
SCREENS = ("left", "right", "wall")
BIDS, ASKS = (97, 98, 99), (101, 102, 103)


def side(rng, prices, most):
    return [[p, rng.randint(1, 2)] for p in rng.sample(prices, rng.randint(0, most))]


def gen(stage, rng):
    names = ("X",) if rng.random() < 0.5 else ("X", "Y")
    calls = [["addSymbol", [c, s]] for c in names for s in CHANNELS[c]]
    rng.shuffle(calls)
    symbols = [a[1] for _, a in calls]
    last, missing, unsure = dict.fromkeys(names, 0), dict.fromkeys(names, 0), set()
    for screen in SCREENS[: rng.randint(1, 3)]:
        for s in rng.sample(symbols, rng.randint(1, len(symbols))):
            calls.append(["watch", [screen, s]])

    def number(c):
        r = rng.random()
        if r < 0.06 and last[c]:
            return rng.randint(1, last[c])
        if r < 0.14:
            missing[c] = last[c] + rng.randint(1, 3)
            last[c] = missing[c]
            unsure.update(CHANNELS[c])
        last[c] += 1
        return last[c]

    for _ in range(rng.randint(5, 50)):
        r, c, screen = rng.random(), rng.choice(names), rng.choice(SCREENS)
        s = rng.choice(CHANNELS[c])
        if stage > 1 and rng.random() < 0.08:
            calls.append(["clear", [c, number(c)]])
        elif r < 0.50:
            prices, name = rng.choice(((BIDS, "BID"), (ASKS, "ASK")))
            calls.append(["update", [c, number(c), s, name, rng.choice(prices), rng.choice((0, 1, 1, 2))]])
        elif r < 0.65:
            if unsure and rng.random() < 0.8:
                s = rng.choice(sorted(unsure))
                c = next(k for k in names if s in CHANNELS[k])
            n = max(0, rng.choice((missing[c] - 1, missing[c], rng.randint(missing[c], last[c]), last[c], last[c] + rng.randint(1, 3))))
            if n >= missing[c]:
                unsure.discard(s)
            calls.append(["snapshot", [s, n, side(rng, BIDS, 3), side(rng, ASKS, 3)]])
        elif r < 0.69:
            calls.append(["watch", [screen, s]])
        elif r < 0.72:
            calls.append(["unwatch", [screen, s]])
        elif r < 0.94:
            calls.append(["poll", [screen, rng.choice((1, 1, 2, 5))]])
        else:
            calls.append(["quote", [s]])
    calls += [["poll", [screen, 10]] for screen in SCREENS] + [["quote", [s]] for s in symbols]
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage < 3:
        return None
    symbols = [f"S{i}" for i in range(8000)]
    calls = [["addSymbol", ["X", s]] for s in symbols]
    walls, desks = [f"wall{i}" for i in range(10)], [f"desk{i}" for i in range(20)]
    calls += [["watch", [w, s]] for w in walls for s in symbols]
    calls += [["watch", [d, s]] for d in desks for s in rng.sample(symbols, 200)]
    # Number 1 is lost, so every symbol needs a snapshot.
    n = 2
    calls.append(["update", ["X", n, "S0", "BID", 1, 1]])
    deep, best = symbols[:3], {}
    for s in symbols:
        depth = 40000 if s in deep else 3
        bids = [[50000 - i, rng.randint(1, 500)] for i in range(depth)]
        asks = [[50001 + i, rng.randint(1, 500)] for i in range(depth)]
        rng.shuffle(bids)
        rng.shuffle(asks)
        calls.append(["snapshot", [s, n, bids, asks]])
        best[s] = [50000, 50001]
    for i in range(40000):
        n += 1
        s = rng.choice(deep) if i % 2 else rng.choice(symbols)
        bid = rng.random() < 0.5
        k, away = (0, -1) if bid else (1, 1)
        r = rng.random()
        if r < 0.3 and abs(best[s][k] - 50000) < 5000 and s in deep:  # the best price goes
            price, size = best[s][k], 0
            best[s][k] += away
        elif r < 0.6:
            price, size = best[s][k], rng.randint(1, 500)
        else:
            price, size = best[s][k] + away * rng.randint(1, 3), rng.randint(1, 500)
        calls.append(["update", ["X", n, s, "BID" if bid else "ASK", price, size]])
        if i % 4 == 0:
            calls.append(["poll", [rng.choice(walls), 1]])
        elif i % 4 == 1:
            calls.append(["poll", [rng.choice(desks), 10]])
    return {"init": [], "calls": calls}
