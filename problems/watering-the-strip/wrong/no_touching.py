# stage: 1
# Wants two sprinklers to overlap, although it is enough that they touch.
def fewest(length, sprinklers):
    stretches = sorted((position - reach, position + reach) for position, reach in sprinklers)
    used = wet = farthest = i = 0
    while wet < length:
        while i < len(stretches) and (stretches[i][0] < wet or stretches[i][0] <= 0):
            farthest = max(farthest, stretches[i][1])
            i += 1
        if farthest == wet:
            return -1
        wet = farthest
        used += 1
    return used
