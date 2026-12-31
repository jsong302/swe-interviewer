# stage: 1
# Counts only the longest stretch that ends at each place.
from collections import Counter


def stretches(songs, k):
    plays, first, total = Counter(), 0, 0
    for song in songs:
        plays[song] += 1
        while len(plays) > k:
            plays[songs[first]] -= 1
            if not plays[songs[first]]:
                del plays[songs[first]]
            first += 1
        total += len(plays) == k
    return total
