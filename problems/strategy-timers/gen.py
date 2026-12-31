def gen(stage, rng):
    strategies = ["mm", "arb", "hedge"][: rng.randint(1, 3)]
    names = ["quote", "retry", "ack", "a"][: rng.randint(1, 4)]
    steps, now, calls = rng.choice(((0, 1, 2), (0, 5, 10), (1, 7, 30))), 0, []
    delays = rng.choice(((0, 1, 2, 3), (5, 10, 15), (0, 10, 20, 40)))
    for _ in range(rng.randint(3, 40)):
        s, n, r = rng.choice(strategies), rng.choice(names), rng.random()
        if stage == 3 and r < 0.22:
            calls.append([rng.choice(("pause", "resume")), [s]])
        elif stage >= 2 and r < 0.36:
            calls.append(["cancel", [s, n]])
        elif r < 0.7:
            calls.append(["start", [s, n, rng.choice(delays)]])
        else:
            now += rng.choice(steps)
            calls.append(["advance", [now]])
    if stage == 3:
        calls += [["resume", [s]] for s in strategies]
    now += rng.choice((*delays, 100))
    calls.append(["advance", [now]])
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage < 2:
        return None
    total, now, calls = 40000, 0, []
    for i in range(total):
        # Stage 3: one busy strategy holds most timers, and 1,000 others hold a few each.
        busy = stage == 2 or i % 5
        calls.append(["start", ["big" if busy else f"s{i // 5 % 1000}", f"t{i}", rng.randint(60000, 90000)]])
    for i in range(12000):
        now += 1
        t = rng.randrange(total)
        owner = "big" if stage == 2 or t % 5 else f"s{t // 5 % 1000}"
        calls.append(["cancel", [owner, f"t{t}"]])
        if stage == 2 or i % 3:
            calls.append(["start", [owner, f"t{t}", rng.randint(60000, 90000)]])
        else:
            who = "big" if i % 2 else f"s{rng.randrange(1000)}"
            calls.append(["pause", [who]])
            calls.append(["advance", [now]])
            now += 1
            calls.append(["resume", [who]])
        calls.append(["advance", [now]])
    calls.append(["advance", [70000]])
    return {"init": [], "calls": calls}
