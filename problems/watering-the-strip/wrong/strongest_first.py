# stage: 1
# Turns on the strongest sprinklers first, until the whole strip is wet.
def fewest(length, sprinklers):
    on = []
    for position, reach in sorted(sprinklers, key=lambda s: -s[1]):
        on.append((position - reach, position + reach))
        wet = 0
        for start, end in sorted(on):
            if start <= wet:
                wet = max(wet, end)
        if wet >= length:
            return len(on)
    return -1
