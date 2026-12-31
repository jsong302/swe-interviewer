def gen(stage, rng):
    unit = rng.choice((1, 1, 100, 100_000_000_000))
    symbols = ["ASH", "ELM", "OAK"][: rng.choice((1, 2, 2, 3) if stage == 1 else (2, 3))]
    top = rng.choice((4, 10, 10))
    limits = {s: rng.randint(top // 2, top) * unit for s in symbols}
    positions = {s: p * unit for s in symbols if (p := rng.choice((0, 0, rng.randint(-top, top), rng.randint(-2, 2))))}
    calls, left, names = [], {}, list(symbols)
    ids = rng.sample(range(1, 60), 25)
    for _ in range(rng.randint(3, 24)):
        r, symbol = rng.random(), rng.choice(symbols)
        if stage > 1 and len(names) < len(symbols) + 3 and r < 0.12:
            name = f"G{len(names) - len(symbols) + 1}"
            members = rng.sample(symbols, rng.randint(1, len(symbols)))
            calls.append(["addGroup", [name, members, rng.randint(3, top + 8) * unit]])
            names.append(name)
        elif r < 0.30:
            calls.append(["worst", [rng.choice(names)]])
        elif stage == 3 and left and r < 0.62:
            id = rng.choice(list(left))
            if r < 0.47:
                size = rng.choice((left[id], rng.randint(1, left[id]))) if left[id] else rng.randint(1, 5)
                left[id] = max(0, left[id] - size)
                calls.append(["fill", [id, size * unit]])
            else:
                calls.append(["cancel", [id]])
        elif stage == 3 and r < 0.70:
            calls.append(["setLimit", [rng.choice(names), rng.randint(0, top + 4) * unit]])
        else:
            id, size = ids[len(left)], rng.randint(1, 5)
            left[id] = size
            calls.append(["send", [id, symbol, rng.choice("BS"), size * unit]])
    calls.append(["worst", [names[-1]]])
    return {"init": [limits, positions], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    n = 20_000
    symbols = [f"S{k}" for k in range(n)]
    limits = {s: 1_000_000_000_000_000 for s in symbols}
    positions = {s: rng.randint(-1_000_000_000_000, 1_000_000_000_000) for s in symbols}
    everything = sum(map(abs, positions.values()))
    calls = [["addGroup", ["ALL", symbols, everything + 5_000_000_000_000_000]]]
    for k in range(4):
        part = symbols[k * 5_000 : (k + 1) * 5_000]
        calls.append(["addGroup", [f"PART{k}", part, sum(abs(positions[s]) for s in part) + 2_000_000_000_000_000]])
    calls += [["addGroup", [f"G{k}", [s], 1_000_000_000_000_000]] for k, s in enumerate(rng.sample(symbols, 15_000))]
    busy, sent = rng.sample(symbols, 200), []
    for id in range(1, 40_001):
        size = rng.randint(1, 1_000_000_000_000)
        calls.append(["send", [id, rng.choice(busy), rng.choice("BS"), size]])
        sent.append((id, size))
        if id % 12 == 0:
            calls.append(["worst", [rng.choice(("ALL", "PART1", rng.choice(busy)))]])
        if stage == 3 and id % 3 == 0:
            i = rng.randrange(len(sent))
            old, size = sent[i]
            sent[i] = sent[-1]
            sent.pop()
            calls.append(["fill", [old, rng.randint(1, size)]] if id % 2 else ["cancel", [old]])
        if stage == 3 and id % 500 == 0:
            calls.append(["setLimit", ["ALL", everything + rng.randint(0, 5_000_000_000_000_000)]])
    return {"init": [limits, positions], "calls": calls}
