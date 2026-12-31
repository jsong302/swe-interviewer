import string
from itertools import pairwise, product


def gen(stage, rng):
    length, letters = rng.choice(((1, "abcd"), (2, "abc"), (2, "bdeo"), (3, "abc"), (3, "aet"), (3, "ost"), (4, "no")))
    words = ["".join(w) for w in product(letters, repeat=length)]
    start, end = rng.sample(words, 2)
    if length > 2:  # far apart, so that there are several ways
        end = "".join(letters[(letters.index(c) + rng.randint(1, len(letters) - 1)) % len(letters)] for c in start)
    chosen = rng.sample(words, rng.randint(len(words) // 3, len(words) * 3 // 4))
    if end not in chosen and rng.random() < 0.9:
        chosen.append(end)
    return {"args": [start, end, chosen]}


def codes(letters, length):
    """All words of this length, each one letter away from the one before, and that letter moves by one place."""
    if length == 0:
        return [""]
    rest = codes(letters, length - 1)
    return [first + word for i, first in enumerate(letters) for word in (rest[::-1] if i % 2 else rest)]


def large(stage, rng):
    # A chain of thousands of words, in which many steps can be made in two ways. Every letter of a code stands there
    # twice, so two codes that do not follow each other are more than one step apart. The last two letters never
    # matter: words with other letters there form copies of the chain, and going through them takes longer.
    letters = rng.sample(string.ascii_lowercase, 26)
    places = rng.sample(range(8), 8)
    endings = [[a, b] for a in rng.sample(letters, 2) for b in rng.sample(letters, 2)]

    def spell(pairs, ending):
        word = [""] * 8
        for place, letter in zip(places, pairs + ending):
            word[place] = letter
        return "".join(word)

    def doubled(code):
        return [letter for letter in code for _ in range(2)]

    every = codes(letters, 3)
    main = [doubled(every[0])]
    for before, after in pairwise(every):
        at = next(i for i in range(3) if before[i] != after[i])
        for changed in (2 * at, 2 * at + 1) if at < 2 else (2 * at,):
            pairs = doubled(before)
            pairs[changed] = after[at]
            main.append(pairs)
        main.append(doubled(after))
        if len(main) * len(endings) > 14_990:
            break
    words = [spell(pairs, ending) for pairs in main for ending in endings]
    start, end = spell(main[0], endings[0]), spell(main[-1], endings[0])
    rng.shuffle(words)
    return {"args": [start, end, words]}
