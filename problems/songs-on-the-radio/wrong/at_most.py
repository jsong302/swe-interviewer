# stage: 1
# Also counts the stretches with fewer different songs.
from collections import Counter


def stretches(songs, k):
    plays = Counter()
    different = first = total = 0
    for last, song in enumerate(songs):
        different += plays[song] == 0
        plays[song] += 1
        while different > k:
            plays[songs[first]] -= 1
            different -= plays[songs[first]] == 0
            first += 1
        total += last - first + 1
    return total
