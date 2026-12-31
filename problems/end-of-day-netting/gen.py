MEMBERS = ("ash", "birch", "cedar", "elm")
SYMBOLS = ("BOLT", "ACME", "CORK")


def life(rng, id):
    """All messages about one trade, in the order in which the exchange made them."""
    terms = lambda: [rng.choice((1, 7, 50, 100, 100)), rng.choice((99, 100, 100, 101, 2500, 3333))]
    out = [["trade", [id, rng.choice(MEMBERS), rng.choice(MEMBERS), rng.choice(SYMBOLS), *terms()]]]
    version = 1
    for _ in range(rng.choice((0, 0, 1, 1, 2, 3))):
        version += rng.choice((1, 1, 2))
        out.append(["amend", [id, version, *terms()]])
    if rng.random() < 0.35:
        out.append(["cancel", [id, version + 1]])
    return out


def gen(stage, rng):
    ids = [f"T{i}" for i in range(1, rng.randint(2, 7))]
    todo = {id: life(rng, id) for id in ids}
    sent, calls, day = {id: [] for id in ids}, [], 1
    for _ in range(rng.randint(5, 45)):
        r, id = rng.random(), rng.choice(ids)
        if stage > 1 and rng.random() < 0.22:
            calls.append([rng.choice(("hold", "release")), [id]])
        elif r < 0.55 and todo[id]:
            message = todo[id].pop(0 if rng.random() < 0.75 else rng.randrange(len(todo[id])))
            sent[id].append(message)
            calls.append(message)
        elif r < 0.68 and sent[id]:
            calls.append(rng.choice(sent[id]))
        elif r < 0.76:
            calls.append(["closeDay", []])
            day += 1
        elif r < 0.83:
            calls.append(["cash", [rng.choice(MEMBERS)]])
        elif r < 0.87:
            calls.append(["shares", [rng.choice(MEMBERS), rng.choice(SYMBOLS)]])
        elif r < 0.93:
            calls.append(["mostOwing", [rng.choice((1, 2, 5))]])
        else:
            calls.append(["statement", [rng.randint(1, day), rng.choice(MEMBERS)]])
    calls.append(["mostOwing", [10]])
    calls += [["statement", [d, m]] for d in range(1, day + 1) for m in MEMBERS]
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage < 3:
        return None
    members, symbols = [f"M{i:05}" for i in range(10000)], [f"S{i}" for i in range(50)]
    calls, versions, day = [], {}, 1
    for i in range(60000):
        r = rng.random()
        if r < 0.6 or not versions:
            id = f"T{i}"
            versions[id] = 1
            calls.append(["trade", [id, *rng.sample(members, 2), rng.choice(symbols), rng.randint(1, 500), rng.randint(100, 50000)]])
            ids = list(versions) if i % 1000 == 0 else ids + [id]
        else:
            id = rng.choice(ids)
            if id in versions:
                versions[id] += 1
                if r < 0.85:
                    calls.append(["amend", [id, versions[id], rng.randint(1, 500), rng.randint(100, 50000)]])
                elif r < 0.9:
                    calls.append(["cancel", [id, versions.pop(id)]])
                else:
                    calls.append([rng.choice(("hold", "hold", "release")), [id]])
        if i % 2:
            calls.append(["mostOwing", [5]])
        elif i % 4:
            calls.append(["cash", [rng.choice(members)]])
        else:
            calls.append(["statement", [rng.randint(1, day), rng.choice(members)]])
        if i % 20000 == 19999:
            calls.append(["closeDay", []])
            day += 1
    return {"init": [], "calls": calls}
