// stage: 2
// Keeps a count for each time in order, and adds the counts up from the start at every question.
import java.util.*;

class ResponseTimes {
    final TreeMap<Integer, Long> counts = new TreeMap<>();
    long total;

    void add(int time) { addMany(time, 1); }

    void addMany(int time, long count) {
        counts.merge(time, count, Long::sum);
        total += count;
    }

    boolean remove(int time) {
        if (!counts.containsKey(time)) return false;
        counts.merge(time, -1L, (a, b) -> a + b == 0 ? null : a + b);
        total--;
        return true;
    }

    Integer middle() { return valueAt((total + 1) / 2); }

    Integer valueAt(long position) {
        if (position < 1) return null;
        for (var e : counts.entrySet()) {
            if (position <= e.getValue()) return e.getKey();
            position -= e.getValue();
        }
        return null;
    }
}
