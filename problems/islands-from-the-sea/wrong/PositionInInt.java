// stage: 1
// The position on a large map does not fit in int, so two far cells can look like the same one.
import java.util.*;

class IslandsFromTheSea {
    /** Groups of numbered items that can be joined. */
    private static final class Islands {
        private final int[] parent; // another cell of the same island, or itself for the cell that stands for the island
        private final int[] size;   // number of cells, kept for the cell that stands for the island
        private int count;

        Islands(int most) {
            parent = new int[most];
            size = new int[most];
        }

        void add(int cell) {
            parent[cell] = cell;
            size[cell] = 1;
            count++;
        }

        void join(int a, int b) {
            int small = find(a), large = find(b);
            if (small == large) return;
            if (size[small] > size[large]) {
                int other = small;
                small = large;
                large = other;
            }
            parent[small] = large;
            size[large] += size[small];
            count--;
        }

        private int find(int cell) {
            while (parent[cell] != cell) {
                parent[cell] = parent[parent[cell]]; // shorten the way for the next search
                cell = parent[cell];
            }
            return cell;
        }
    }

    static List<Integer> countIslands(int rows, int cols, int[][] cells) {
        Map<Integer, Integer> land = new HashMap<>(); // position on the map -> number of the cell, in order of appearance
        Islands islands = new Islands(cells.length);
        List<Integer> counts = new ArrayList<>(cells.length);
        for (int[] cell : cells) {
            int row = cell[0], col = cell[1], number = land.size();
            if (land.putIfAbsent(position(row, col, cols), number) == null) {
                islands.add(number);
                // Rows -1 and `rows` hold no land, so they need no check.
                int[] neighbours = {
                    position(row - 1, col, cols), position(row + 1, col, cols),
                    position(row, (col + cols - 1) % cols, cols), position(row, (col + 1) % cols, cols)
                };
                for (int neighbour : neighbours) {
                    Integer other = land.get(neighbour);
                    if (other != null) islands.join(number, other);
                }
            }
            counts.add(islands.count);
        }
        return counts;
    }

    private static int position(int row, int col, int cols) {
        return row * cols + col;
    }
}
