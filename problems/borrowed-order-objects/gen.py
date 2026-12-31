def gen(stage, rng):
    next_id = rng.randint(1, 9)
    calls = [["borrow", [rng.randint(0, 2), next_id]]]
    next_id += 1
    for _ in range(rng.randint(2, 6)):
        what = rng.choice(("borrow", "borrow", "hand", "hand", "handNew", "finish"))
        if what == "borrow":
            calls.append(["borrow", [rng.randint(0, 2), next_id]])
            next_id += rng.randint(1, 5)
        elif what == "hand":
            calls.append(["hand", [rng.randint(0, 2), rng.randint(0, 2)]])
        else:
            calls.append([what, [rng.randint(0, 2)]])
    calls += [["ids", []], ["faults", []]]
    if rng.random() < 0.2:
        calls.append(["copies", []])
    return {"init": [], "calls": calls}
