// stage: 2
import java.util.*;

/** One layer of changes for each open transaction. A question looks through the layers. */
class KeyStore {
    private final List<Map<String, String>> layers = new ArrayList<>(); // key -> value, or null if removed in this layer

    KeyStore() { layers.add(new HashMap<>()); }

    void set(String key, String value) { top().put(key, value); }

    String get(String key) {
        for (int i = layers.size() - 1; i >= 0; i--) {
            if (layers.get(i).containsKey(key)) return layers.get(i).get(key);
        }
        return null;
    }

    boolean remove(String key) {
        if (get(key) == null) return false;
        top().put(key, null);
        return true;
    }

    void begin() { layers.add(new HashMap<>()); }

    boolean commit() {
        if (layers.size() == 1) return false;
        Map<String, String> changes = layers.remove(layers.size() - 1);
        top().putAll(changes);
        return true;
    }

    boolean rollback() {
        if (layers.size() == 1) return false;
        layers.remove(layers.size() - 1);
        return true;
    }

    int count(String value) {
        Map<String, String> seen = new HashMap<>();
        for (Map<String, String> layer : layers) seen.putAll(layer);
        return Collections.frequency(seen.values(), value);
    }

    private Map<String, String> top() { return layers.get(layers.size() - 1); }
}
