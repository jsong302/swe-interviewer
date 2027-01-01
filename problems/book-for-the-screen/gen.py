def gen(stage, rng):
    actions, left, names = [], {}, rng.sample("abcdefgh", 8)
    for _ in range(rng.randint(4, 9)):
        kind = rng.choice(("add", "add", "trade", "trade", "cancel", "snapshot", "snapshot", "mark"))
        busy = [i for i, size in left.items() if size > 1]
        if kind == "trade" and busy:
            i = rng.choice(busy)
            size = rng.randint(1, left[i] - 1)
            left[i] -= size
            actions.append(["trade", i, size])
        elif kind == "cancel" and left:
            i = rng.choice(list(left))
            del left[i]
            actions.append(["cancel", i])
        elif kind in ("snapshot", "mark") and left:
            actions.append([kind])
        elif names:
            i = names.pop(0)
            left[i] = rng.randint(2, 9)
            side = rng.choice(("buy", "sell"))
            actions.append(["add", i, side, rng.choice((98, 99) if side == "buy" else (101, 102)), left[i]])
    return {"args": [actions]}
