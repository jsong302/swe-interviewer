# For every question, reads the log from the start and lets the rules knock each other out.
def desks(lines):
    return [answer(lines[:i], line[4:]) for i, line in enumerate(lines) if line.startswith("ASK ")]


def answer(before, symbol):
    removed = {line[7:] for line in before if line.startswith("REMOVE ")}
    winner = None
    for line in before:
        if line.startswith("ADD "):
            _, rule, pattern, desk = line.split()
            if rule not in removed and covers(pattern, symbol) and (winner is None or not beats(winner[0], pattern)):
                winner = (pattern, desk)
    return winner[1] if winner else "-"


def covers(pattern, symbol):
    return pattern == symbol or pattern.endswith("*") and pattern[:-1] in {symbol[:n] for n in range(len(symbol) + 1)}


def beats(one, other):
    """True if the first is more specific, when both cover the same symbol."""
    if one.endswith("*") != other.endswith("*"):
        return other.endswith("*")
    return len(one) > len(other)
