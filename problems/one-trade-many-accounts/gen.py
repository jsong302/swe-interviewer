def gen(stage, rng):
    names = ["ash", "birch", "cedar", "elm", "fir", "oak"]
    if rng.random() < 0.1:
        names += [f"oak{i}" for i in range(2, 50)]
    calls, live = [], {}  # trade -> units that can still trade
    made = 0
    for _ in range(rng.randint(4, 30)):
        r = rng.random()
        if not live or (r < 0.12 and made < 3):
            made += 1
            trade = f"T{made}"
            accounts = rng.sample(names, rng.randint(1, min(len(names), rng.choice((6, 50)))))
            top = rng.choice((3, 10, 200, 1_000_000_000 // len(accounts)))
            wanted = [rng.randint(1, top) if rng.random() < 0.6 else rng.randint(1, 3) for _ in accounts]
            if rng.random() < 0.2:
                wanted = [wanted[0]] * len(wanted)
            live[trade] = sum(wanted)
            calls.append(["start", [trade, accounts, wanted]])
            continue
        trade = rng.choice(list(live))
        left = live[trade]
        if r < 0.75 and left:
            qty = rng.randint(1, left) if rng.random() < 0.1 else rng.randint(1, min(left, rng.choice((1, 3, 8, max(1, left // 6)))))
            live[trade] -= qty
            calls.append(["traded", [trade, qty]])
        elif r < 0.83:
            del live[trade]
            calls.append(["finish", [trade]])
        elif r < 0.9:
            calls.append([rng.choice(("waiting", "given")), [trade]])
        else:
            calls.append(["holding", [rng.choice(names)]])
    calls += [["finish", [trade]] for trade in live] + [["holding", [name]] for name in names]
    return {"init": [], "calls": calls}


def large(stage, rng):
    return None
