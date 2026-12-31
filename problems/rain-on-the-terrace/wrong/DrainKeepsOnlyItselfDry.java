// stage: 1
// Takes the water off the tile with the drain, but does not let the tiles around it run out.
import java.util.*;

class RainOnTheTerrace {
    static long heldWater(int[][] heights, int[][] drains) {
        int rows = heights.length, cols = heights[0].length;
        boolean[][] settled = new boolean[rows][cols], drained = new boolean[rows][cols];
        for (int[] d : drains) drained[d[0]][d[1]] = true;
        PriorityQueue<int[]> border = new PriorityQueue<>(Comparator.comparingInt(tile -> tile[0]));
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (r > 0 && r < rows - 1 && c > 0 && c < cols - 1) continue;
                settled[r][c] = true;
                border.add(new int[] {heights[r][c], r, c});
            }
        }
        long water = 0;
        while (!border.isEmpty()) {
            int[] tile = border.poll();
            for (int[] step : new int[][] {{-1, 0}, {1, 0}, {0, -1}, {0, 1}}) {
                int r = tile[1] + step[0], c = tile[2] + step[1];
                if (r < 0 || r == rows || c < 0 || c == cols || settled[r][c]) continue;
                settled[r][c] = true;
                int level = Math.max(tile[0], heights[r][c]);
                if (!drained[r][c]) water += level - heights[r][c];
                border.add(new int[] {level, r, c});
            }
        }
        return water;
    }
}
