# stage: 1
# Remembers where each song was played last, and looks through all of them to find the one that drops out.
def stretches(songs, k):
    return with_at_most(songs, k) - with_at_most(songs, k - 1)


def with_at_most(songs, most):
    last_play, first, total = {}, 0, 0
    for i, song in enumerate(songs):
        last_play[song] = i
        if len(last_play) > most:
            gone = min(last_play.values())
            del last_play[songs[gone]]
            first = gone + 1
        total += i - first + 1
    return total
