# stage: 1
from fractions import Fraction


def convert(currencies, offers, start, amount, target, most):
    held = [Fraction(0)] * currencies
    held[start] = Fraction(amount)
    conversions = 0
    for count in range(1, most + 1):
        after = held.copy()
        for sold, bought, rate, least in offers:
            if held[sold] >= least:
                after[bought] = max(after[bought], held[sold] * Fraction(rate, 1_000_000))
        if after[target] > held[target]:
            conversions = count
        held = after
    return [int(held[target]), conversions]
