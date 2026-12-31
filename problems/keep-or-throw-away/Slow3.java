// stage: 2
import java.util.*;

/** Remembers the old values of each transaction in a map of its own, and joins two maps at every inner commit. */
class KeyStore {
    private final Map<String, String> values = new HashMap<>();
    private final Map<String, Integer> holders = new HashMap<>();
    private final Deque<Map<String, Optional<String>>> before = new ArrayDeque<>();

    void set(String key, String value) { change(key, value); }

    String get(String key) { return values.get(key); }

    boolean remove(String key) {
        if (!values.containsKey(key)) return false;
        change(key, null);
        return true;
    }

    void begin() { before.push(new HashMap<>()); }

    boolean commit() {
        if (before.isEmpty()) return false;
        Map<String, Optional<String>> inner = before.pop();
        if (!before.isEmpty()) inner.forEach(before.peek()::putIfAbsent);
        return true;
    }

    boolean rollback() {
        if (before.isEmpty()) return false;
        before.pop().forEach((key, value) -> put(key, value.orElse(null)));
        return true;
    }

    int count(String value) { return holders.getOrDefault(value, 0); }

    private void change(String key, String value) {
        if (!before.isEmpty()) before.peek().putIfAbsent(key, Optional.ofNullable(values.get(key)));
        put(key, value);
    }

    private void put(String key, String value) {
        String old = values.remove(key);
        if (old != null) holders.merge(old, -1, Integer::sum);
        if (value == null) return;
        values.put(key, value);
        holders.merge(value, 1, Integer::sum);
    }
}
