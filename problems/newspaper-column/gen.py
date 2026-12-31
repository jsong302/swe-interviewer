import string


def gen(stage, rng):
    width = rng.choice((3, 5, 8, 10, 12, 16))
    longest = min(width, rng.choice((2, 4, 7, 10)))
    words = []
    for _ in range(rng.choice((0, 1, 3, 6, 9, 12, 16))):
        length = width if rng.random() < 0.07 else rng.randint(1, longest)
        words.append("".join(rng.choice("abcdeilmnorstu") for _ in range(length)))
    if words and len(words[-1]) < width and rng.random() < 0.3:
        words[-1] += rng.choice(string.punctuation)
    return {"args": [words, width]}


def large(stage, rng):
    letters = string.ascii_letters + string.digits + string.punctuation
    words = ["".join(rng.choices(letters, k=rng.choice((2, 3, 4, 5, 6, 7, 8)))) for _ in range(200_000)]
    return {"args": [words, 15]}
