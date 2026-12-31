// stage: 1
// A song that has left the stretch stays in the map with a count of zero, and is still counted.
import java.util.*;

class SongsOnTheRadio {
    static long stretches(int[] songs, int k) {
        return withAtMost(songs, k) - withAtMost(songs, k - 1);
    }

    private static long withAtMost(int[] songs, int most) {
        Map<Integer, Integer> plays = new HashMap<>();
        long total = 0;
        int first = 0;
        for (int last = 0; last < songs.length; last++) {
            plays.merge(songs[last], 1, Integer::sum);
            while (plays.size() > most && first <= last) {
                plays.merge(songs[first], -1, Integer::sum);
                first++;
            }
            total += last - first + 1;
        }
        return total;
    }
}
