// stage: 3
import java.util.*;

class KeyStore {
    private static final long FOREVER = Long.MAX_VALUE;

    private record Entry(String value, long until) {}

    private record Change(String key, Entry before) {}

    private record End(long until, String key) {}

    private long now = 0;
    private final Map<String, Entry> entries = new HashMap<>(); // every key that exists
    private final Map<String, Integer> holders = new HashMap<>(); // value -> how many keys hold it
    /** Some of these entries have been replaced since. */
    private final PriorityQueue<End> ends = new PriorityQueue<>(Comparator.comparingLong(End::until));
    private final Deque<Change> log = new ArrayDeque<>(); // every change inside a transaction, the latest first
    private final Deque<Integer> marks = new ArrayDeque<>(); // size of the log at the start of each open transaction

    void set(String key, String value) { change(key, new Entry(value, FOREVER)); }

    String get(String key) {
        Entry entry = entries.get(key);
        return entry == null ? null : entry.value();
    }

    boolean remove(String key) {
        if (!entries.containsKey(key)) return false;
        change(key, null);
        return true;
    }

    private final Deque<Long> clocks = new ArrayDeque<>();

    void begin() {
        marks.push(log.size());
        clocks.push(now);
    }

    boolean commit() {
        if (marks.isEmpty()) return false;
        marks.pop();
        clocks.pop();
        if (marks.isEmpty()) log.clear();
        return true;
    }

    boolean rollback() {
        if (marks.isEmpty()) return false;
        int mark = marks.pop();
        now = clocks.pop();
        while (log.size() > mark) {
            Change change = log.pop();
            put(change.key(), change.before());
        }
        return true;
    }

    int count(String value) { return holders.getOrDefault(value, 0); }

    void setUntil(String key, String value, long until) {
        change(key, new Entry(value, until));
        if (until > now) ends.add(new End(until, key));
    }

    void advance(long newNow) {
        now = newNow;
        while (!ends.isEmpty() && ends.peek().until() <= now) {
            String key = ends.poll().key();
            Entry entry = entries.get(key);
            if (entry != null && entry.until() <= now) put(key, null);
        }
    }

    private void change(String key, Entry entry) {
        if (!marks.isEmpty()) log.push(new Change(key, entries.get(key)));
        put(key, entry);
    }

    /** The only place that writes an entry. Null, or an entry whose time is over, leaves no key. */
    private void put(String key, Entry entry) {
        Entry old = entries.remove(key);
        if (old != null) holders.merge(old.value(), -1, (a, b) -> a + b == 0 ? null : a + b);
        if (entry != null && entry.until() > now) {
            entries.put(key, entry);
            holders.merge(entry.value(), 1, Integer::sum);
        }
    }
}
