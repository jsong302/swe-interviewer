// stage: 1
// Grows a stretch from every start until it has too many different songs.
import java.util.*;

class SongsOnTheRadio {
    static long stretches(int[] songs, int k) {
        long total = 0;
        for (int start = 0; start < songs.length; start++) {
            Set<Integer> seen = new HashSet<>();
            for (int i = start; i < songs.length; i++) {
                seen.add(songs[i]);
                if (seen.size() > k) break;
                if (seen.size() == k) total++;
            }
        }
        return total;
    }
}
