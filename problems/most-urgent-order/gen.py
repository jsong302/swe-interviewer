def gen(stage, rng):
    actions, names, time, waiting, held = [], rng.sample("abcdefghij", 10), 100, 0, False
    levels = rng.choice(((1, 1, 2, 3), (1, 4, 4, 20), (7, 7, 999_999, 1_000_000)))
    for _ in range(rng.randint(5, 11)):
        draw = rng.random()
        if held and draw < 0.25:
            actions.append(["put back"])
            waiting, held = waiting + 1, False
        elif draw < 0.5 and (waiting or draw < 0.27):
            actions.append(["take"])
            held = waiting > 0
            waiting = max(0, waiting - 1)
        elif names:
            time += rng.choice((0, 0, 1, 5))
            actions.append(["put", names.pop(), rng.choice(levels), time])
            waiting += 1
    return {"args": [actions]}
