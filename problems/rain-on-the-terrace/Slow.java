// stage: 1
// Lowers the level of every tile to what its neighbours allow, again and again, until nothing changes.
import java.util.*;

class RainOnTheTerrace {
    static long heldWater(int[][] heights, int[][] drains) {
        int rows = heights.length, cols = heights[0].length;
        int[][] level = new int[rows][cols];
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                boolean edge = r == 0 || r == rows - 1 || c == 0 || c == cols - 1;
                level[r][c] = edge ? heights[r][c] : 1_000_000_000;
            }
        }
        for (int[] d : drains) level[d[0]][d[1]] = heights[d[0]][d[1]];
        boolean changed = true;
        while (changed) {
            changed = false;
            for (int r = 1; r < rows - 1; r++) {
                for (int c = 1; c < cols - 1; c++) {
                    int lowest = Math.min(Math.min(level[r - 1][c], level[r + 1][c]), Math.min(level[r][c - 1], level[r][c + 1]));
                    int next = Math.max(heights[r][c], lowest);
                    if (next < level[r][c]) {
                        level[r][c] = next;
                        changed = true;
                    }
                }
            }
        }
        long water = 0;
        for (int r = 0; r < rows; r++) for (int c = 0; c < cols; c++) water += level[r][c] - heights[r][c];
        return water;
    }
}
