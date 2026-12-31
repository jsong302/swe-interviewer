// stage: 2
// Looks at every result for its end each time the clock moves.
import java.util.*;

class ResultStore {
    record Entry(int value, long until) {}

    final long limit;
    long now;
    final Map<Integer, Entry> entries = new LinkedHashMap<>(16, 0.75f, true);

    ResultStore(long limit) { this.limit = limit; }

    int get(int key) {
        Entry e = entries.get(key);
        return e == null ? -1 : e.value();
    }

    void put(int key, int value) { putUntil(key, value, Long.MAX_VALUE); }

    void putUntil(int key, int value, long until) {
        entries.remove(key);
        if (until <= now) return;
        if (entries.size() == limit) entries.remove(entries.keySet().iterator().next());
        entries.put(key, new Entry(value, until));
    }

    void setTime(long time) {
        now = time;
        entries.values().removeIf(e -> e.until() <= now);
    }

    long used() { return entries.size(); }
}
