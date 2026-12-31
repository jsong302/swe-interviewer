UNIT = 1_000_000  # rates are quoted for this much of the currency sold


def convert(currencies, offers, start, amount, target, most):
    held = [0] * currencies  # the most of each currency that the conversions so far can give
    held[start] = amount
    conversions = 0
    for count in range(1, most + 1):
        after = held.copy()
        for sold, bought, rate, least in offers:
            if held[sold] >= least:
                received = held[sold] * rate // UNIT
                if received > after[bought]:
                    after[bought] = received
        if after == held:
            break  # further conversions cannot help either
        if after[target] > held[target]:
            conversions = count
        held = after
    return [held[target], conversions]
