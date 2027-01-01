GROUPS = (
    (("101.5", "101.50", "101.500"), ("101.25", "101.250"), ("101", "101.0")),
    (("200", "200.0", "200.00"), ("20", "20.0"), ("200.5", "200.50")),
    (("0", "0.0", "0.00"), ("-0.25", "-0.250"), ("0.125", "0.1250")),
    (("7.0001", "7.00010"), ("7.0002", "7.00020"), ("7", "7.0")),
    (("-30", "-30.0"), ("-3", "-3.00"), ("-3.5", "-3.50")),
)


def gen(stage, rng):
    group = rng.choice(GROUPS)
    used = rng.sample(group, rng.randint(1, 3))
    calls = [["add", [rng.choice(rng.choice(used)), rng.randint(1, 50)]] for _ in range(rng.randint(2, 4))]
    if rng.random() < 0.5:
        calls.insert(rng.randint(1, len(calls)), ["report", []])
    calls.append(["at", [rng.choice(rng.choice(used))]])
    calls.append(["report", []])
    return {"init": [], "calls": calls}
