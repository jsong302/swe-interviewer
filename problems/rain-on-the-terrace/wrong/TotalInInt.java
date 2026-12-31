// stage: 1
// Adds the units up in int, which is too small for deep water on a few tiles.
import java.util.*;

class RainOnTheTerrace {
    private static final int[][] STEPS = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};

    /** A tile whose water level is known. */
    private record Tile(int level, int row, int col) {}

    static long heldWater(int[][] heights, int[][] drains) {
        int rows = heights.length, cols = heights[0].length;
        boolean[][] settled = new boolean[rows][cols];
        // Settled tiles whose neighbours are still to be looked at, lowest water level first.
        PriorityQueue<Tile> border = new PriorityQueue<>(Comparator.comparingInt(Tile::level));

        // Water leaves over the outer edge and through the drains, so the level there is the height of the tile.
        for (int[] drain : drains) settled[drain[0]][drain[1]] = true;
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (r == 0 || r == rows - 1 || c == 0 || c == cols - 1) settled[r][c] = true;
                if (settled[r][c]) border.add(new Tile(heights[r][c], r, c));
            }
        }

        int water = 0;
        while (!border.isEmpty()) {
            Tile tile = border.poll();
            for (int[] step : STEPS) {
                int r = tile.row() + step[0], c = tile.col() + step[1];
                if (r < 0 || r == rows || c < 0 || c == cols || settled[r][c]) continue;
                settled[r][c] = true;
                int level = Math.max(tile.level(), heights[r][c]);
                water += level - heights[r][c];
                border.add(new Tile(level, r, c));
            }
        }
        return water;
    }
}
