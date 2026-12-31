def gen(stage, rng):
    held = {"AB": 0, "CD": 0, "EF": 0}
    calls = []
    top = rng.choice((8, 60, 900))
    for _ in range(rng.randint(2, 25)):
        s, r = rng.choice(list(held)), rng.random()
        price = rng.randint(1, rng.choice((20, 5000)))
        if r < 0.4:
            q = rng.randint(1, top)
            held[s] += q
            calls.append(["buy", [s, q, price]])
        elif r < 0.7 and held[s]:
            q = held[s] if rng.random() < 0.35 else rng.randint(1, held[s])
            held[s] -= q
            calls.append(["sell", [s, q, price]])
        elif r < 0.76 and held[s] < 20000:
            k = rng.choice((2, 3, 10))
            held[s] *= k
            calls.append(["split", [s, k]])
        elif r < 0.85:
            calls.append(["averageCost", [s]])
        elif r < 0.94:
            calls.append(["openCost", [s]])
        else:
            calls.append(["realised", []])
    calls += [["openCost", [s]] for s in held] + [["realised", []]]
    return {"init": [rng.choice((0, 35, 50, 125))], "calls": calls}
