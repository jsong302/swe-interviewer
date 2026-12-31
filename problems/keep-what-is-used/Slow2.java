// stage: 2
// Keeps the keys in a list in order of use, and searches the list at every use.
import java.util.*;

class ResultStore {
    record Entry(int key, int value, long until) {}

    final long limit;
    long now;
    final Map<Integer, Entry> entries = new HashMap<>();
    final List<Integer> order = new ArrayList<>();
    final PriorityQueue<Entry> ends = new PriorityQueue<>(Comparator.comparingLong(Entry::until));

    ResultStore(long limit) { this.limit = limit; }

    int get(int key) {
        Entry e = entries.get(key);
        if (e == null) return -1;
        order.remove((Integer) key);
        order.add(key);
        return e.value();
    }

    void put(int key, int value) { putUntil(key, value, Long.MAX_VALUE); }

    void putUntil(int key, int value, long until) {
        forget(key);
        if (until <= now) return;
        if (entries.size() == limit) forget(order.get(0));
        Entry e = new Entry(key, value, until);
        entries.put(key, e);
        order.add(key);
        ends.add(e);
    }

    void setTime(long time) {
        now = time;
        while (!ends.isEmpty() && ends.peek().until() <= now) {
            Entry e = ends.poll();
            if (entries.get(e.key()) == e) forget(e.key());
        }
    }

    long used() { return entries.size(); }

    void forget(int key) {
        if (entries.remove(key) != null) order.remove((Integer) key);
    }
}
