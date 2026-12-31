from collections import Counter


def stretches(songs, k):
    return with_at_most(songs, k) - with_at_most(songs, k - 1)


def with_at_most(songs, most):
    """How many stretches have at most `most` different songs."""
    plays = Counter()  # song -> times it was played from `first` to `last`
    different = first = total = 0
    for last, song in enumerate(songs):
        different += plays[song] == 0
        plays[song] += 1
        while different > most:
            plays[songs[first]] -= 1
            different -= plays[songs[first]] == 0
            first += 1
        total += last - first + 1  # one for each start from `first` to `last`
    return total
