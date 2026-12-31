# stage: 1
# One pass can use several conversions, so the count is wrong and the limit is passed.
def convert(currencies, offers, start, amount, target, most):
    held = [0] * currencies
    held[start] = amount
    conversions = 0
    for count in range(1, most + 1):
        before = held[target]
        for sold, bought, rate, least in offers:
            if held[sold] >= least:
                held[bought] = max(held[bought], held[sold] * rate // 1_000_000)
        if held[target] > before:
            conversions = count
    return [held[target], conversions]
