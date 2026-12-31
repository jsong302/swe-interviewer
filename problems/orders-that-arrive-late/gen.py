def gen(stage, rng):
    delay, unit = rng.choice((1, 2, 2, 5)), rng.choice((1, 1, 1, 100_000_000_000))
    base, width = rng.choice((10, 10, 999_999_990)), rng.choice((1, 3, 3, 5))
    calls, time, sent = [], rng.choice((0, 0, 500, 2_147_483_640)), []
    first = rng.choice((0, 0, 0, 999_999_999_960))
    ids = [first + id for id in rng.sample(range(41), 41)]
    for _ in range(rng.randint(3, 28)):
        time += rng.choice((0, 0, 1, 1, 2, 4))
        r, side, price = rng.random(), rng.choice("BS"), base + rng.randint(1, width)
        if r < 0.28 or not sent:
            sent.append(ids.pop())
            calls.append(["send", [time, sent[-1], side, price, rng.randint(1, 9) * unit]])
        elif r < 0.38:
            calls.append(["filled", [rng.choice(sent)]])
        elif r < 0.52 and stage > 1:
            calls.append(["cancel", [time, rng.choice(sent)]])
        elif r < 0.68 and stage > 2:
            calls.append(["waiting", [time, side, price, rng.randint(0, 9) * unit]])
        else:
            calls.append(["trade", [time, price, rng.randint(1, 5) * unit]])
    calls += [["filled", [id]] for id in sent]
    return {"init": [delay], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    calls, time, n = [], 0, 30_000
    for id in range(1, n + 1):
        if stage == 2 or id % 8 == 0:  # far away from the prices that trade
            side = rng.choice("BS")
            price = rng.randint(1, 400_000) if side == "B" else rng.randint(600_000, 999_999)
            calls.append(["send", [time, id, side, price, rng.randint(1, 10_000)]])
        else:  # everybody at one price
            if id % 40 == 1:
                calls.append(["waiting", [time, "B", 500_000, rng.randint(0, 1_000_000_000_000)]])
            calls.append(["send", [time, id, "B", 500_000, rng.randint(1, 1_000_000_000_000)]])
        time += 1
    time += 100
    for k in range(28_000):
        time += 1
        if stage == 2:
            price, size = rng.randint(400_000 - k // 100, 600_000 + k // 100), rng.randint(1, 1_000)
        else:
            price, size = 500_000 + rng.randint(0, 1), rng.randint(1, 60_000_000)
        calls.append(["trade", [time, price, size]])
        if k % 4 == 0:
            calls.append(["cancel", [time, rng.randint(1, n)]])
        if k % 4 == 2:
            calls.append(["filled", [rng.randint(1, n)]])
    calls.append(["trade", [time + 1, 499_000, 1]])
    return {"init": [100], "calls": calls}
