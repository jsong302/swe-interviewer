// stage: 2
import java.util.*;

/** Keeps the gaps in order and looks through them from the left. */
class CellStore {
    private final Map<Integer, Integer> blocks = new HashMap<>();
    private final TreeMap<Integer, Integer> gaps = new TreeMap<>();

    CellStore(int cells) { gaps.put(0, cells); }

    int take(int size) {
        for (var gap : gaps.entrySet()) {
            int start = gap.getKey(), length = gap.getValue();
            if (length < size) continue;
            gaps.remove(start);
            if (length > size) gaps.put(start + size, length - size);
            blocks.put(start, size);
            return start;
        }
        return -1;
    }

    int giveBack(int start) {
        Integer size = blocks.remove(start);
        if (size == null) return 0;
        int length = size;
        Integer behind = gaps.remove(start + size);
        if (behind != null) length += behind;
        var before = gaps.lowerEntry(start);
        if (before != null && before.getKey() + before.getValue() == start) gaps.put(before.getKey(), before.getValue() + length);
        else gaps.put(start, length);
        return size;
    }
}
