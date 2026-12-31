# stage: 1
# Looks through all sprinklers again for each one it turns on.
def fewest(length, sprinklers):
    wet = used = 0
    while wet < length:
        farthest = max((p + r for p, r in sprinklers if p - r <= wet), default=wet)
        if farthest <= wet:
            return -1
        wet = farthest
        used += 1
    return used
