// stage: 3
// Adds the sizes up in 32 bits before it compares them with the limit.
import java.util.*;

class ResultStore {
    private static final long NEVER = Long.MAX_VALUE;

    private record Entry(int key, int value, long size, long until) implements Comparable<Entry> {
        /** The entry that ends first comes first. */
        @Override
        public int compareTo(Entry other) {
            return until != other.until ? Long.compare(until, other.until) : Integer.compare(key, other.key);
        }
    }

    private final long limit;
    private long used;
    private long now;

    // Every entry is in both. The map keeps the one unused for longest first.
    private final Map<Integer, Entry> entries = new LinkedHashMap<>(16, 0.75f, true);
    private final TreeSet<Entry> byEnd = new TreeSet<>();

    ResultStore(long limit) {
        this.limit = limit;
    }

    int get(int key) {
        Entry entry = entries.get(key);
        return entry == null ? -1 : entry.value();
    }

    void put(int key, int value) {
        putSized(key, value, 1, NEVER);
    }

    void putUntil(int key, int value, long until) {
        putSized(key, value, 1, until);
    }

    List<Integer> putSized(int key, int value, long size, long until) {
        remove(entries.get(key));
        List<Integer> forgotten = new ArrayList<>();
        if (until <= now || size > limit) return forgotten;
        while ((int) (used + size) > limit) {
            Entry oldest = entries.values().iterator().next();
            remove(oldest);
            forgotten.add(oldest.key());
        }
        Entry entry = new Entry(key, value, size, until);
        entries.put(key, entry);
        byEnd.add(entry);
        used += size;
        return forgotten;
    }

    void setTime(long time) {
        now = time;
        while (!byEnd.isEmpty() && byEnd.first().until() <= now) remove(byEnd.first());
    }

    long used() {
        return used;
    }

    /** Takes an entry out of everything. Does nothing for null. */
    private void remove(Entry entry) {
        if (entry == null) return;
        entries.remove(entry.key());
        byEnd.remove(entry);
        used -= entry.size();
    }
}
