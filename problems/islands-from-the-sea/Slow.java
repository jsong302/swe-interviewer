// stage: 1
// Counts the islands again from the beginning after every step.
import java.util.*;

class IslandsFromTheSea {
    record Cell(int row, int col) {}

    static List<Integer> countIslands(int rows, int cols, int[][] cells) {
        Set<Cell> land = new HashSet<>();
        List<Integer> counts = new ArrayList<>();
        for (int[] rowCol : cells) {
            land.add(new Cell(rowCol[0], rowCol[1]));
            Set<Cell> seen = new HashSet<>();
            int count = 0;
            for (Cell start : land) {
                if (!seen.add(start)) continue;
                count++;
                Deque<Cell> todo = new ArrayDeque<>(List.of(start));
                while (!todo.isEmpty()) {
                    Cell cell = todo.pop();
                    List<Cell> around = List.of(
                        new Cell(cell.row() - 1, cell.col()), new Cell(cell.row() + 1, cell.col()),
                        new Cell(cell.row(), (cell.col() + cols - 1) % cols), new Cell(cell.row(), (cell.col() + 1) % cols));
                    for (Cell next : around) if (land.contains(next) && seen.add(next)) todo.push(next);
                }
            }
            counts.add(count);
        }
        return counts;
    }
}
