def gen(stage, rng):
    n = rng.randint(2, 3)
    calls = []
    for _ in range(rng.randint(2, 6)):
        what = rng.choice(("copyOver", "copyOver", "moveOver", "moveOver", "copyOut", "moveOut"))
        places = 2 if what.endswith("Over") else 1
        calls.append([what, [rng.randrange(n) for _ in range(places)]])
    calls += [["amounts", []], ["used", []], ["takesInMoves", []]]
    return {"init": [[10 * rng.randint(1, 9) for _ in range(n)]], "calls": calls}
