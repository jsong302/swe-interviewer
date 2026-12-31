import java.util.*;

class SongsOnTheRadio {
    static long stretches(int[] songs, int k) {
        return withAtMost(songs, k) - withAtMost(songs, k - 1);
    }

    /** How many stretches have at most `most` different songs. */
    private static long withAtMost(int[] songs, int most) {
        Map<Integer, Integer> plays = new HashMap<>(); // song -> times it was played from `first` to `last`
        long total = 0;
        int first = 0;
        for (int last = 0; last < songs.length; last++) {
            plays.merge(songs[last], 1, Integer::sum);
            while (plays.size() > most) {
                plays.computeIfPresent(songs[first], (song, times) -> times == 1 ? null : times - 1);
                first++;
            }
            total += last - first + 1; // one for each start from `first` to `last`
        }
        return total;
    }
}
