def gen(stage, rng):
    sizes = [rng.randint(0 if i else 1, 3) for i in range(rng.randint(2, 3))]
    lists = [[rng.randint(1, 99) for _ in range(n)] for n in sizes]
    calls = []
    for _ in range(rng.randint(3, 7)):
        what = rng.choice(("copyNew", "copyOver", "copyOver", "moveNew", "moveOver", "moveOver", "set", "set", "grow"))
        a, b = rng.randrange(len(sizes)), rng.randrange(len(sizes))
        if what == "grow":
            calls.append([what, []])
        elif what == "set":
            full = [i for i, n in enumerate(sizes) if n]
            if full:
                a = rng.choice(full)
                calls.append([what, [a, rng.randrange(sizes[a]), rng.randint(1, 99)]])
        elif what.endswith("New"):
            calls.append([what, [a]])
            sizes.append(sizes[a])
            if what == "moveNew":
                sizes[a] = 0
        else:
            calls.append([what, [a, b]])
            if a != b:
                sizes[b] = sizes[a]
                if what == "moveOver":
                    sizes[a] = 0
    calls += [["prices", []], ["finish", []]]
    return {"init": [lists], "calls": calls}
