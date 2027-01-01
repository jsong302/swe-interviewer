def gen(stage, rng):
    """Plays both sides: requests and replies need time to travel, so they can cross."""
    ids = ["A", "B", "C"][: rng.choice((1, 1, 2, 3))]
    refuses, fills = rng.choice((0.2, 0.5)), rng.choice((0.1, 0.3))
    top = rng.choice((10, 100, 1_000_000_000_000))
    calls, line = [], []  # line: messages from the exchange that have not arrived yet
    theirs = {}  # the truth at the exchange: size, traded, done, accepted, requests on their way
    ours = {}  # what we have seen: size, traded, cancelled, accepted, requests without an answer

    def answer(id):
        x = theirs[id]
        want = x["asked"].pop(0)
        if x["done"] or rng.random() < refuses:
            line.append(["refused", [id]])
            return
        if want is None:
            x["done"] = True
        else:
            x["size"] = want
            x["done"] = x["traded"] >= want
        line.append(["confirmed", [id]])

    def arrive():
        name, args = line.pop(0)
        o = ours[args[0]]
        if name == "accepted":
            o["accepted"] = True
        elif name == "filled":
            o["traded"] += args[1]
        else:
            want = o["asked"].pop(0)
            if name == "confirmed" and want is None:
                o["cancelled"] = True
            elif name == "confirmed":
                o["size"] = want
        calls.append([name, args])
        calls.append([rng.choice(("openQty", "status")), [args[0]]])

    for id in ids:
        size = rng.randint(1, top)
        calls.append(["send", [id, size]])
        theirs[id] = {"size": size, "traded": 0, "done": False, "accepted": False, "asked": []}
        ours[id] = {"size": size, "traded": 0, "cancelled": False, "accepted": False, "asked": []}
        if rng.random() < 0.8:
            theirs[id]["accepted"] = True
            line.append(["accepted", [id]])
            arrive()
    for _ in range(rng.randint(4, 45)):
        r, id = rng.random(), rng.choice(ids)
        x, o = theirs[id], ours[id]
        if r < 0.3:
            want = None if rng.random() < 0.15 else rng.randint(1, top)
            calls.append(["askCancel", [id]] if want is None else ["askChange", [id, want]])
            if o["accepted"] and not o["cancelled"] and o["traded"] < o["size"] and None not in o["asked"]:
                o["asked"].append(want)
                x["asked"].append(want)
        elif r < 0.6:
            if not x["accepted"]:
                x["accepted"] = True
                line.append(["accepted", [id]])
            elif not x["done"] and rng.random() < fills:
                left = x["size"] - x["traded"]
                qty = left if rng.random() < 0.15 else rng.randint(1, max(1, left // 3))
                x["traded"] += qty
                x["done"] = x["traded"] == x["size"]
                line.append(["filled", [id, qty]])
            elif x["asked"]:
                answer(id)
        elif r < 0.9:
            if line:
                arrive()
        else:
            calls.append([rng.choice(("openQty", "status")), [id]])
    for id in ids:
        while theirs[id]["asked"]:
            answer(id)
    while line:
        arrive()
    for id in ids:
        calls += [["openQty", [id]], ["status", [id]]]
    return {"init": [], "calls": calls}


def large(stage, rng):
    return None
