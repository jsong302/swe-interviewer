def fewest(length, sprinklers):
    stretches = sorted((position - reach, position + reach) for position, reach in sprinklers)
    used = 0
    wet = 0  # with the sprinklers used so far, everything from 0 to here is wet
    farthest = 0  # how far one more sprinkler can take it without leaving a gap
    i = 0
    while wet < length:
        while i < len(stretches) and stretches[i][0] <= wet:
            farthest = max(farthest, stretches[i][1])
            i += 1
        if farthest == wet:
            return -1
        wet = farthest
        used += 1
    return used
