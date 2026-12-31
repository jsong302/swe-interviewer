# stage: 1
# Takes the options with the most gain for each unit of capital first.
def share_capital(capital, strategies):
    options = [(-gain / size, i, k) for i, sizes in enumerate(strategies) for k, (size, gain) in enumerate(sizes)]
    taken, left, total = [-1] * len(strategies), capital, 0
    for _, i, k in sorted(options):
        size, gain = strategies[i][k]
        if taken[i] == -1 and size <= left:
            taken[i] = k
            left -= size
            total += gain
    return [total, *taken]
