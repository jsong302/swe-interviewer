def stretches(songs, k):
    n = len(songs)
    return sum(len(set(songs[start:end])) == k for start in range(n) for end in range(start + 1, n + 1))
