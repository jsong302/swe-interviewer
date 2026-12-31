# stage: 1
def convert(currencies, offers, start, amount, target, most):
    best = [0, 0]

    def follow(currency, money, count, seen):
        if currency == target and (money > best[0] or money == best[0] and count < best[1]):
            best[:] = [money, count]
        if count < most:
            for sold, bought, rate, least in offers:
                if sold == currency and bought not in seen and money >= least:
                    follow(bought, money * rate // 1_000_000, count + 1, seen | {bought})

    follow(start, amount, 0, {start})
    return best
