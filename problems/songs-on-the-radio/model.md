# Model answer

**The idea.** "Exactly `k`" is hard to count directly. "At most `k`" is easy. Every stretch with at most `k` different songs
has either exactly `k` or at most `k - 1`. So the answer is the count for at most `k` minus the count for at most `k - 1`.

**Counting "at most".** Move the end of a stretch through the list one entry at a time. Keep the earliest start for which
the stretch still has few enough different songs, and how often each song is played in it. A new entry may
add a different song. Then move the start forward until enough songs have dropped out completely.

For one end, every later start works too, because leaving entries out never adds a song. So the
number of stretches with this end is simply the length from the earliest start to the end.

**Why one moving start is not enough.** For "exactly `k`", the starts that fit one end form a range: too early means too many songs,
too late means too few. One position cannot describe a range. The two counts give its two ends. The same can be
done in a single pass with two starts and two sets of counts.

**Cost.** Both the start and the end only move forward, so each entry is added once and removed at most once per count. With a hash map, the expected work is
linear in the length of the list, whatever `k` is. Memory is linear in the number of different songs.

**Traps**

- Counting one stretch for each end, and so missing the shorter ones with the same songs.
- Leaving a song in the map with zero plays and then using the size of the map.
- The size of the answer. A list of 200,000 equal entries has 20,000,100,000 stretches with one song, which
  does not fit in 32 bits.
- Growing a stretch from every start. This is quadratic when stretches with `k` songs are long.
- Looking through all songs of the stretch to find the one that drops out. This costs up to `k` steps for each entry.
- `k - 1` is 0 when `k` is 1. The start then moves past the end, and the count for that end must be 0.

**Worth saying out loud.** "I count two easier things and subtract. If the list arrived as a live stream, the same method would work, but the entries
since the earliest start would have to be kept in memory."
