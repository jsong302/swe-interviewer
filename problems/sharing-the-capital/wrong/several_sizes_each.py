# stage: 1
# Updates one row in place, so a strategy may be given more than one of its sizes.
LEFT_OUT = -1


def share_capital(capital, strategies):
    # One unit of gain outweighs all the capital, so the best worth is the
    # highest gain first, and the least capital among equal gains.
    unit = capital + 1

    # best[c]: the highest worth of the strategies seen so far with c units of capital.
    best = [0] * (capital + 1)
    choices = []  # for each strategy, the option to take at each amount of capital
    for options in reversed(strategies):
        later = best
        choice = [LEFT_OUT] * (capital + 1)
        for option, (size, gain) in enumerate(options):
            worth = gain * unit - size
            for left in range(size, capital + 1):
                candidate = later[left - size] + worth
                if candidate > best[left]:
                    best[left] = candidate
                    choice[left] = option
        choices.append(choice)

    total, taken, left = 0, [], capital
    for options, choice in zip(strategies, reversed(choices)):
        option = choice[left]
        taken.append(option)
        if option != LEFT_OUT:
            size, gain = options[option]
            total += gain
            left -= size
    return [total, *taken]
