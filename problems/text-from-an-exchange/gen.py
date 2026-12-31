import re

SYMBOLS = ("ACME", "ZX", "ES=F", "B10", "Q")
NOTES = ("late", "a=b", "8=X1", "10=5", "269=B")
JUNK = ("8=X1|", "8=X1|9=", "|", "10=000|", "?", "8=X2|9=5|", "58=8=X1|")
FRAME = re.compile(r"8=X1\|9=(\d{1,4})\|")


def close(start):
    return f"{start}10={sum(start.encode()) % 256:03d}|"


def message(rng, prices, sizes, longest, off=0):
    entries = []
    for _ in range(rng.randint(0, longest)):
        fields = [f"270={rng.randint(*prices)}|"]
        if rng.random() < 0.7:
            fields.append(f"271={rng.randint(*sizes)}|")
        rng.shuffle(fields)
        entries.append(f"269={rng.choice('BS')}|" + "".join(fields))
    body = f"55={rng.choice(SYMBOLS)}|268={len(entries)}|" + "".join(entries)
    if rng.random() < 0.25:
        body += f"58={rng.choice(NOTES)}|"
    width = rng.choice((1, 1, 1, 1, 3, 4))  # some lengths have zeros in front
    return close(f"8=X1|9={len(body) + off:0{width}d}|{body}")


def damaged(rng, make):
    kind = rng.randrange(6)
    if kind == 0:  # the wrong length, and a checksum that fits it
        return make(off=rng.choice((-2, -1, 1, 2)))
    good = make()
    if kind == 1:  # the end is missing
        return good[: -rng.randint(1, len(good) - 6)]
    if kind == 2:  # a length that is no number, or far too large
        return close(re.sub(r"9=\d+", rng.choice(("9=", "9=4x", "9=9999", "9=99999999999999999999")), good[:-7], count=1))
    if kind == 3:  # the wrong checksum
        return f"{good[:-4]}{(int(good[-4:-1]) + rng.randint(1, 255)) % 256:03d}|"
    at = rng.randrange(5, len(good))  # one character changed or lost
    other = rng.choice("0123456789|=B".replace(good[at], "")) if kind == 4 else ""
    return good[:at] + other + good[at + 1 :]


def looks_valid(text):
    for header in FRAME.finditer(text):
        end = header.end() + int(header[1])
        if text[end : end + 7] == close(text[header.start() : end])[-7:]:
            yield text[header.start() : end + 7]


def pieces(rng, parts, share, make, junk):
    """The pieces of a text, and the valid messages among them."""
    text, sent = [], set()
    for _ in range(parts):
        if rng.random() < share:
            text.append(damaged(rng, make))
        else:
            text.append(make())
            sent.add(text[-1])
        if rng.random() < junk:
            text.append(rng.choice(JUNK))
    return text, sent


def gen(stage, rng):
    def make(off=0):
        return message(rng, (98, 103), (1, 20), 2, off)

    while True:
        text, sent = pieces(rng, rng.choice((1, 2, 3, 4)), 0.35, make, 0.3)
        text = "".join(text)
        # Damage must never look like a valid message with another content.
        if sent.issuperset(looks_valid(text)):
            return {"args": [text]}


def large(stage, rng):
    def make(off=0):
        return message(rng, (90_000, 110_000), (1, 5_000), 2, off)

    while True:
        text, sent = [], set()
        for _ in range(700):
            more, good = pieces(rng, 100, 0.03, make, 0.1)
            text += [*more, "8=X1|" * 200]  # the line sent only the start, again and again
            sent |= good
        text = "".join(text)
        if len(text) <= 5_000_000 and sent.issuperset(looks_valid(text)):
            return {"args": [text]}
