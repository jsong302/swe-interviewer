# stage: 1
# Thinks in whole millimetres and lets the next sprinkler start one after the last wet one.
def fewest(length, sprinklers):
    stretches = sorted((position - reach, position + reach) for position, reach in sprinklers)
    used = wet = farthest = i = 0
    while wet < length:
        while i < len(stretches) and stretches[i][0] <= wet + (used > 0):
            farthest = max(farthest, stretches[i][1])
            i += 1
        if farthest == wet:
            return -1
        wet = farthest
        used += 1
    return used
