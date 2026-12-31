import re

BOUND = 9 * 10**18


class TooBig(Exception):
    pass


def checked(value):
    if value is not None and abs(value) > BOUND:
        raise TooBig
    return value


def total(tokens, texts, inside=()):
    """Reads and works out one sum from a list of tokens. Raises TooBig if a value leaves the allowed range."""

    def atom():
        token = tokens.pop(0)
        if token == "(":
            value = total(tokens, texts, inside)
            tokens.pop(0)
            return value
        if token in "+-":
            value = atom()
            return -value if token == "-" and value is not None else value
        if token.isdigit():
            return checked(int(token))
        known = token in texts and token not in inside
        return total(split(texts[token]), texts, (*inside, token)) if known else None

    def product():
        value = atom()
        while tokens and tokens[0] in "*/":
            op, other = tokens.pop(0), atom()
            if value is None or other is None or op == "/" and other == 0:
                value = None
            elif op == "*":
                value = checked(value * other)
            else:
                value = abs(value) // abs(other) * (1 if (value < 0) == (other < 0) else -1)
        return value

    value = product()
    while tokens and tokens[0] in "+-":
        op, other = tokens.pop(0), product()
        value = None if value is None or other is None else checked(value + other if op == "+" else value - other)
    return value


def split(text):
    return re.findall(r"\d+|[a-z]+|\S", text)


def formula(rng, stage, names, depth=0):
    small = stage == 3 or rng.random() < 0.8
    tokens = []
    for i in range(rng.choice((1, 2, 2, 3) if names else (1, 2, 2, 3, 3, 4)) if depth == 0 else rng.choice((1, 2, 2, 3))):
        if i:
            tokens.append(rng.choice("+-**/" if small else "+-/**"))
        for _ in range(3 if stage > 1 else 0):  # never more than three signs in a row
            if rng.random() < (0.05 if names else 0.12):
                tokens.append(rng.choice("--+"))
        if stage > 1 and depth < (1 if names else 3) and rng.random() < 0.25:
            tokens += ["(", *formula(rng, stage, names, depth + 1), ")"]
        elif names and rng.random() < 0.55:
            tokens.append(names[0] if rng.random() < 0.5 else rng.choice(names))
        elif i and tokens[-1] == "/" and rng.random() < 0.08:
            tokens.append("0")
        elif small:
            tokens.append(str(rng.randint(0 if rng.random() < 0.4 else 1, 12)))
        else:
            tokens.append(str(rng.randint(1, 10 ** rng.choice((1, 6, 9, 10, 18)))))
    return tokens


def spaced(rng, tokens):
    gap = rng.choice(("", " ", "  "))
    text = "".join(token + (gap if rng.random() < 0.8 else "") for token in tokens)
    return rng.choice(("", "", " ")) + text


def gen(stage, rng):
    names = rng.sample(["cost", "fee", "net", "rate", "size"], rng.randint(2, 5)) if stage == 3 else []
    texts, calls = {}, []
    if rng.random() < 0.8:  # most sessions begin with plain numbers for some names
        texts = {name: str(rng.randint(1, 20)) for name in names[rng.randint(0, 1) :]}
        calls = [["define", [name, text]] for name, text in texts.items()]
    wanted = rng.randint(1, 4) if stage < 3 else len(calls) + rng.randint(3, 14)
    while len(calls) < wanted:
        name = rng.choice(names) if names and rng.random() < 0.55 else None
        # Mostly use names from further down the list, so that not every session ends in a circle.
        usable = names[names.index(name) + 1 :] if name and rng.random() < 0.85 else names
        text = spaced(rng, formula(rng, stage, usable))
        try:
            if name:
                changed = {**texts, name: text}
                for each in changed:
                    total([each], changed)
                texts = changed
                calls.append(["define", [name, text]])
            else:
                if names and rng.random() < 0.7:
                    text = rng.choice(names[:2] if rng.random() < 0.6 else names)
                total(split(text), texts)
                calls.append(["evaluate", [text]])
        except TooBig:
            continue
    return {"init": [], "calls": calls}


def word(prefix, n):
    letters = ""
    while n:
        n, rest = divmod(n, 26)
        letters = chr(97 + rest) + letters
    return prefix + letters


def large(stage, rng):
    if stage < 3:
        return None
    # A tree of sums: 4,096 numbers at the bottom, and one name at the top that depends on all of them.
    leaves = 4096
    node = lambda i: word("n", i)  # noqa: E731
    calls = [["define", [node(i), str(rng.randint(-1000, 1000))]] for i in range(leaves, 2 * leaves)]
    calls += [["define", [node(i), f"{node(2 * i)} + {node(2 * i + 1)}"]] for i in range(leaves - 1, 0, -1)]
    # On top of it 87 levels of two names, and each uses both names below it. The longest way has 100 names.
    p, q = (lambda i: word("p", i)), (lambda i: word("q", i))
    calls += [["define", [p(1), node(1)]], ["define", [q(1), f"0 + {node(1)}"]]]
    for i in range(2, 88):
        calls.append(["define", [p(i), f"({p(i - 1)} + {q(i - 1)}) / 2"]])
        calls.append(["define", [q(i), f"{p(i - 1)} - -{q(i - 1)} - {p(i - 1)}"]])
    calls.append(["evaluate", [f"{p(87)} - {q(87)}"]])
    for k in range(5000):
        text = str(rng.randint(-1000, 1000)) if k % 50 else "7 / 0"
        i = rng.randrange(leaves, 2 * leaves)
        calls += [["define", [node(i), text]], ["evaluate", [node(1)]]]
        if k % 50 == 0:
            calls.append(["define", [node(i), str(k)]])
    calls.append(["evaluate", [f"{p(87)} + {node(1)}"]])
    return {"init": [], "calls": calls}
