def gen(stage, rng):
    names = rng.sample(rng.choice((["ASH", "ASK", "ASHBY", "BAY"], ["B", "BAY", "BAYLOR", "COD"], ["ELM", "ELMWOOD", "HELM", "M"])), 3)
    calls = []
    for _ in range(rng.randint(4, 7)):
        what = rng.choice(("trade", "trade", "trade", "limit", "limit", "volume", "volume", "setUsualLimit", "setUsualLimit", "setLimit"))
        name = rng.choice(names)
        if what == "trade":
            calls.append([what, [name, 10 * rng.randint(1, 9)]])
        elif what == "setUsualLimit":
            calls.append([what, [10 * rng.randint(3, 12)]])
        elif what == "setLimit":
            calls.append([what, [name, 10 * rng.randint(2, 15)]])
        else:
            calls.append([what, [name]])
    calls += [["limit", [rng.choice(names)]], ["clients", []], ["average", []]]
    return {"init": [10 * rng.randint(4, 9)], "calls": calls}
