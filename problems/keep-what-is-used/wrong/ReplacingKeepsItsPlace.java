// stage: 1
// Replacing a value does not count as a use of the key.
import java.util.*;

class ResultStore {
    private static final long NEVER = Long.MAX_VALUE;

    private record Entry(int key, int value, long size, long until) {}

    private final long limit;
    private long used;
    private long now;

    // Every entry is in both. The map keeps the one unused for longest first.
    private final Map<Integer, Entry> entries = new LinkedHashMap<>();
    private final TreeSet<Entry> byEnd =
            new TreeSet<>(Comparator.comparingLong(Entry::until).thenComparingInt(Entry::key));

    ResultStore(long limit) {
        this.limit = limit;
    }

    int get(int key) {
        Entry entry = entries.remove(key);
        if (entry == null) return -1;
        entries.put(key, entry);
        return entry.value();
    }

    void put(int key, int value) {
        putSized(key, value, 1, NEVER);
    }

    void putUntil(int key, int value, long until) {
        putSized(key, value, 1, until);
    }

    List<Integer> putSized(int key, int value, long size, long until) {
        Entry old = entries.get(key);
        if (old != null && old.size() == size && until > now) {
            Entry changed = new Entry(key, value, size, until);
            entries.put(key, changed);
            byEnd.remove(old);
            byEnd.add(changed);
            return new ArrayList<>();
        }
        remove(old);
        List<Integer> forgotten = new ArrayList<>();
        if (until <= now || size > limit) return forgotten;
        while (used + size > limit) {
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
