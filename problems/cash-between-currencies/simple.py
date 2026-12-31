# Keeps every amount that some route can give, after exactly 0, 1, 2, ... conversions.
def convert(currencies, offers, start, amount, target, most):
    states, seen = {(start, amount)}, []
    for count in range(most + 1):
        seen += [(money, -count) for currency, money in states if currency == target]
        states = {(o[1], money * o[2] // 1_000_000) for currency, money in states for o in offers if o[0] == currency and money >= o[3]}
    money, count = max(seen, default=(0, 0))
    return [money, -count] if money else [0, 0]
