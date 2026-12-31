# stage: 1
def convert(currencies, offers, start, amount, target, most):
    held = [0] * currencies
    held[start] = amount
    best, conversions = 0, 0
    for count in range(1, most + 1):
        after = held.copy()
        for sold, bought, rate, least in offers:
            if held[sold] >= least:
                after[bought] = max(after[bought], held[sold] * rate // 1_000_000)
        if after[target] > best:
            best, conversions = after[target], count
        held = after
    return [best, conversions]
