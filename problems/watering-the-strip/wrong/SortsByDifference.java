// stage: 1
// Sorts by the difference of two starts, which can outgrow an int.
import java.util.*;

class WateringTheStrip {
    private record Stretch(long start, long end) {}

    static int fewest(int length, int[][] sprinklers) {
        List<Stretch> stretches = new ArrayList<>(sprinklers.length);
        for (int[] sprinkler : sprinklers) {
            long position = sprinkler[0], reach = sprinkler[1];
            stretches.add(new Stretch(position - reach, position + reach));
        }
        stretches.sort((a, b) -> (int) (a.start() - b.start()));

        int used = 0, i = 0;
        long wet = 0;      // with the sprinklers used so far, everything from 0 to here is wet
        long farthest = 0; // how far one more sprinkler can take it without leaving a gap
        while (wet < length) {
            while (i < stretches.size() && stretches.get(i).start() <= wet) {
                farthest = Math.max(farthest, stretches.get(i).end());
                i++;
            }
            if (farthest == wet) return -1;
            wet = farthest;
            used++;
        }
        return used;
    }
}
