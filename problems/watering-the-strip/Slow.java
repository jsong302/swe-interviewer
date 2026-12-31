// stage: 1
// Looks through all sprinklers again for each one it turns on.
class WateringTheStrip {
    static int fewest(int length, int[][] sprinklers) {
        long wet = 0;
        int used = 0;
        while (wet < length) {
            long farthest = wet;
            for (int[] s : sprinklers) if ((long) s[0] - s[1] <= wet) farthest = Math.max(farthest, (long) s[0] + s[1]);
            if (farthest == wet) return -1;
            wet = farthest;
            used++;
        }
        return used;
    }
}
