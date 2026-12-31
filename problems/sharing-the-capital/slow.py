# stage: 1
# Tries each size of the first strategy, and shares what is left between the others in the same way.
def share_capital(capital, strategies):
    def best(i, left):
        if i == len(strategies):
            return 0, 0, []
        gain, used, taken = best(i + 1, left)
        top = (gain, used, [-1, *taken])
        for k, (size, earned) in enumerate(strategies[i]):
            if size <= left:
                gain, used, taken = best(i + 1, left - size)
                if (gain + earned, -used - size) > (top[0], -top[1]):
                    top = (gain + earned, used + size, [k, *taken])
        return top

    gain, _, taken = best(0, capital)
    return [gain, *taken]
