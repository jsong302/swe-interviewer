// stage: 1
import java.util.*;

class CellStore {
    private static final int LARGEST = 64; // no block has more cells than this

    private final Map<Integer, Integer> blocks = new HashMap<>(); // start -> length of each block in use
    private final TreeMap<Integer, Integer> gaps = new TreeMap<>(); // start -> length of each longest stretch of free cells
    /** Starts of gaps by length, smallest first. The last set also holds every longer gap. */
    private final List<TreeSet<Integer>> starts = new ArrayList<>();

    CellStore(int cells) {
        for (int length = 0; length <= LARGEST; length++) starts.add(new TreeSet<>());
        openGap(0, cells);
    }

    int take(int size) {
        int start = leftmost(size);
        if (start == -1) return -1;
        int length = closeGap(start);
        blocks.put(start, size);
        openGap(start + size, length - size);
        return start;
    }

    int giveBack(int start) {
        for (var block : blocks.entrySet()) {
            if (block.getKey() <= start && start < block.getKey() + block.getValue()) {
                start = block.getKey();
                break;
            }
        }
        Integer size = blocks.remove(start);
        if (size == null) return 0;
        int first = start, end = start + size;
        var before = gaps.lowerEntry(start);
        if (before != null && before.getKey() + before.getValue() == start) {
            first = before.getKey();
            closeGap(first);
        }
        end += closeGap(end);
        openGap(first, end - first);
        return size;
    }

    int resize(int start, int size) {
        Integer old = blocks.get(start);
        if (old == null) return -1;
        int end = start + old;
        int room = old + gaps.getOrDefault(end, 0);
        if (size <= room) {
            closeGap(end);
            blocks.put(start, size);
            openGap(start + size, room - size);
            return start;
        }
        int moved = take(size);
        if (moved != -1) giveBack(start);
        return moved;
    }

    private int leftmost(int size) {
        int best = -1;
        for (var candidates : starts.subList(size, LARGEST + 1)) {
            if (!candidates.isEmpty() && (best == -1 || candidates.first() < best)) best = candidates.first();
        }
        return best;
    }

    private void openGap(int start, int length) {
        if (length == 0) return;
        gaps.put(start, length);
        starts.get(Math.min(length, LARGEST)).add(start);
    }

    /** Forgets the gap that begins here and returns its length, or 0 if there is none. */
    private int closeGap(int start) {
        Integer length = gaps.remove(start);
        if (length == null) return 0;
        starts.get(Math.min(length, LARGEST)).remove(start);
        return length;
    }
}
