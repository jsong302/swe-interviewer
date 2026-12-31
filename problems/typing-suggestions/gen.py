PHRASES = [
    "s", "sea", "sea salt", "sea view", "seal", "seat", "see", "set", "set menu", "song", "soup", "sun", " sea", " tea", "  ",
    "t", "tea", "tea pot", "tea time", "ten", "tent", "to do", "to go", "top", "top ten",
]  # fmt: skip


def gen(stage, rng):
    phrases = rng.sample(PHRASES, rng.randint(3, len(PHRASES)))
    if rng.random() < 0.6:
        first = rng.choice("sstt ")
        phrases = [p for p in PHRASES if p[0] == first]
    most = rng.choice((2, 5, 40))
    calls = [["used", [p, rng.randint(1, most)]] for p in phrases if rng.random() < 0.8]
    rng.shuffle(calls)
    for _ in range(rng.randint(3, 12 if stage == 1 else 24)):
        r, phrase = rng.random(), rng.choice(phrases)
        if stage == 3 and r < 0.4:
            what = rng.choice(("reduce", "block", "block", "unblock"))
            calls.append([what, [phrase, rng.randint(1, most)] if what == "reduce" else [phrase]])
        elif r < 0.6:
            calls.append(["used", [phrase, rng.randint(1, most)]])
        else:
            start = phrase[: rng.randint(1, min(4, len(phrase)))] if rng.random() < 0.95 else rng.choice(["q", " ", "sz"])
            calls.append(["suggest", [start]])
    calls.append(["suggest", [phrases[0][0]]])
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    # 25,000 phrases. Nearly all begin with "s", as when every note of a team begins with the same word.
    count, letters = 25000, "abcdefghijklmnop "
    phrases = {"s" * 20}
    while len(phrases) < count:
        phrases.add(("s" if rng.random() < 0.95 else rng.choice("ab ")) + "".join(rng.choices(letters, k=rng.randint(4, 5))))
    phrases = rng.sample(sorted(phrases), count)
    total = {phrase: rng.randint(1, 1_000_000) for phrase in phrases}
    calls = [["used", [phrase, times]] for phrase, times in total.items()]
    if stage == 2:
        for i in range(12000):
            calls.append(["used", [rng.choice(phrases), rng.randint(1, 1_000_000_000 if i % 4 == 0 else 1_000_000)]])
            calls += [["suggest", [start]] for start in ("s", rng.choice(("a", "b", " ", "se", "sa")), *"sssssss")]
        return {"init": [], "calls": calls}
    # The best phrase of all is blocked, or loses its uses, again and again.
    ranked = sorted((phrase for phrase in phrases if phrase[0] == "s"), key=lambda phrase: (-total[phrase], phrase))
    for i, phrase in enumerate(ranked[:22000]):
        calls += [["block", [phrase]] if i % 4 else ["reduce", [phrase, total[phrase]]], ["suggest", ["s"]]]
        if i % 16 == 1:
            calls += [["unblock", [phrase]], ["suggest", [phrase[:2]]], ["block", [phrase]], ["used", [phrase, 1_000_000_000]]]
    return {"init": [], "calls": calls}
