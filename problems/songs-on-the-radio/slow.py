# stage: 1
# Grows a stretch from every start until it has too many different songs.
def stretches(songs, k):
    total = 0
    for start in range(len(songs)):
        seen = set()
        for i in range(start, len(songs)):
            seen.add(songs[i])
            if len(seen) > k:
                break
            total += len(seen) == k
    return total
