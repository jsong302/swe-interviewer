// stage: 1
// Adds position and reach as 32-bit numbers.
import java.util.*;

class WateringTheStrip {
    static int fewest(int length, int[][] sprinklers) {
        int[][] stretches = new int[sprinklers.length][];
        for (int i = 0; i < stretches.length; i++) {
            stretches[i] = new int[] {sprinklers[i][0] - sprinklers[i][1], sprinklers[i][0] + sprinklers[i][1]};
        }
        Arrays.sort(stretches, Comparator.comparingInt((int[] s) -> s[0]));
        int used = 0, i = 0, wet = 0, farthest = 0;
        while (wet < length) {
            while (i < stretches.length && stretches[i][0] <= wet) farthest = Math.max(farthest, stretches[i++][1]);
            if (farthest == wet) return -1;
            wet = farthest;
            used++;
        }
        return used;
    }
}
