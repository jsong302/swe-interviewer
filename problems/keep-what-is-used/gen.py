def gen(stage, rng):
    first, keys = rng.choice((0, 1, 1000, 999_999_990)), rng.randint(2, 6)
    unit = 1_000_000_000 if stage == 3 and rng.random() < 0.2 else 1
    limit = rng.randint(1, 4) if stage < 3 else rng.randint(1, 10) * unit
    now, calls = 0, []
    for _ in range(rng.randint(3, 16 if stage == 1 else 26)):
        key, value, r = first + rng.randrange(keys), rng.randint(0, 99), rng.random()
        if r < 0.3:
            calls.append(["get", [key]])
        elif stage == 1 or r < 0.4:
            calls.append(["put", [key, value]])
        elif r < 0.55:
            now += rng.choice((0, 1, 2, 5))
            calls.append(["setTime", [now]])
        elif r < 0.65:
            calls.append(["used", []])
        else:
            until = max(0, now + rng.choice((-1, 0, 1, 2, 3, 5, 9, 20)))
            if stage == 3 and r < 0.92:
                size = unit if unit > 1 else rng.randint(1, 5)
                calls.append(["putSized", [key, value, size, until]])
            else:
                calls.append(["putUntil", [key, value, until]])
    return {"init": [limit], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    limit, results, now, calls = 40_000 if stage == 2 else 130_000, 40_000 if stage == 2 else 10_000, 5_000_000_000, []
    calls.append(["setTime", [now]])
    for key in range(results):
        # Some results end soon, one or two at every step of the clock. Most stay good for a long time.
        end = now + (rng.randint(1, 20_000) if key % 2 and key > 300 else rng.randint(100_000, 1_000_000))
        if stage == 2:
            calls.append(["putUntil", [key, rng.randint(0, 999), end]])
        else:
            calls.append(["putSized", [key, rng.randint(0, 999), 1 + key % 2, end]])
    for step in range(20_000 if stage == 2 else 3_000):
        now += 1
        calls.append(["setTime", [now]])
        for _ in range(5 if stage == 2 else 2):  # most questions are about a few busy keys
            calls.append(["get", [rng.randrange(300) if rng.random() < 0.8 else rng.randrange(results)]])
        end = now + rng.randint(1, 40_000)
        if stage == 2:
            calls.append(["putUntil", [rng.randrange(80_000), rng.randint(0, 999), end]])
        else:
            size = 120_000 if step % 1_000 == 0 else rng.randint(1, 3)
            calls.append(["putSized", [rng.randrange(2 * results), rng.randint(0, 999), size, end]])
        if step % 10 == 0:
            calls.append(["used", []])
    if stage == 3:  # as many small results as fit, and then one that needs all the room
        calls += [["put", [key, 7]] for key in range(100_000, 100_000 + limit)]
        calls += [["used", []], ["putSized", [1, 8, limit, now + 1]], ["used", []]]
    return {"init": [limit], "calls": calls}
