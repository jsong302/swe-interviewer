def gen(stage, rng):
    keys, values = "abAB"[: rng.choice((1, 2, 2, 3, 4))], ["x", "y", "X"][: rng.randint(1, 3)]
    calls, now, nesting = [], 0, rng.choice((0.1, 0.16, 0.22))
    for _ in range(rng.randint(4, 16 if stage == 1 else 28)):
        r, key = rng.random(), rng.choice(keys)
        if r < nesting:
            calls.append(["begin", []])
            continue
        if r < 2 * nesting:
            calls.append([rng.choice(("commit", "rollback")), []])
            continue
        r = rng.random()
        if stage == 3 and r < 0.4:
            if r < 0.22:
                calls.append(["setUntil", [key, rng.choice(values), max(0, now + rng.randint(-1, 5))]])
            else:
                now += rng.randint(0, 4)
                calls.append(["advance", [now]])
        elif r < 0.62:
            calls.append(["set", [key, rng.choice(values)]])
        elif r < 0.72:
            calls.append(["remove", [key]])
        elif r < 0.88 or stage == 1:
            calls.append(["get", [key]])
        else:
            calls.append(["count", [rng.choice("xyX")]])
    if rng.random() < 0.6:  # end the open transactions one by one, and look at a key each time
        for _ in range(rng.randint(1, 5)):
            calls += [[rng.choice(("commit", "rollback")), []], ["get", [rng.choice(keys)]]]
    calls += [["get", [key]] for key in keys]
    if stage > 1:
        calls += [["count", [value]] for value in values]
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    keys = 20000
    value = lambda: f"v{rng.randrange(500)}"  # noqa: E731
    calls = [["set", [f"k{i}", value()]] for i in range(keys)]
    if stage == 2:
        # Short transactions one after the other, then 10,000 inside each other.
        key = lambda: f"k{rng.randrange(keys)}"  # noqa: E731
        for i in range(2000):
            calls += [["begin", []], ["set", [key(), value()]], ["count", [value()]], ["rollback" if i % 4 else "commit", []]]
        for i in range(10000):
            calls.append(["begin", []])
            if i % 2:
                calls += [["set", [key(), value()]], ["remove", [key()]], ["get", [key()]], ["get", ["new"]], ["count", [value()]]]
        # The innermost one makes very many changes, and then all but the outermost are kept.
        calls += [["set", [key(), value()]] for _ in range(66000)]
        for i in range(9999):
            calls.append(["commit", []])
            if i % 2:
                calls.append(["count", [value()]])
        calls += [["rollback", []], *[["count", [f"v{i}"]] for i in range(500)]]
        return {"init": [], "calls": calls}
    # Most keys last for a very long time, a few end with every step of the clock.
    calls = [["setUntil", [f"k{i}", value(), 10**15 - i % 1000]] for i in range(keys)]
    for i in range(1, 8001):
        key = f"k{rng.randrange(keys)}"
        calls += [["begin", []], ["setUntil", [key, value(), i + rng.randint(1, 9)]], ["advance", [i]]]
        calls += [["count", [value()]], ["rollback" if i % 2 else "commit", []], ["get", [key]]]
    calls += [["advance", [10**15 - 500]], ["count", ["v1"]], ["advance", [10**15]], ["count", ["v1"]]]
    return {"init": [], "calls": calls}
