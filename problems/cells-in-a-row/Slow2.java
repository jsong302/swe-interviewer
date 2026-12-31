// stage: 2
import java.util.*;

/** Groups the gaps by length, and looks through a whole group for its lowest start. */
class CellStore {
    private static final int LARGEST = 64;

    private final Map<Integer, Integer> blocks = new HashMap<>(), gaps = new HashMap<>(), ends = new HashMap<>();
    private final List<Set<Integer>> groups = new ArrayList<>();

    CellStore(int cells) {
        for (int length = 0; length <= LARGEST; length++) groups.add(new HashSet<>());
        open(0, cells);
    }

    int take(int size) {
        int start = Integer.MAX_VALUE;
        for (Set<Integer> group : groups.subList(size, LARGEST + 1)) for (int gap : group) start = Math.min(start, gap);
        if (start == Integer.MAX_VALUE) return -1;
        int length = close(start);
        blocks.put(start, size);
        open(start + size, length - size);
        return start;
    }

    int giveBack(int start) {
        Integer size = blocks.remove(start);
        if (size == null) return 0;
        int first = ends.getOrDefault(start, start), end = start + size;
        if (first < start) close(first);
        end += close(end);
        open(first, end - first);
        return size;
    }

    private void open(int start, int length) {
        if (length == 0) return;
        gaps.put(start, length);
        ends.put(start + length, start);
        groups.get(Math.min(length, LARGEST)).add(start);
    }

    private int close(int start) {
        Integer length = gaps.remove(start);
        if (length == null) return 0;
        ends.remove(start + length);
        groups.get(Math.min(length, LARGEST)).remove(start);
        return length;
    }
}
