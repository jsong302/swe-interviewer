import java.util.HashMap;
import java.util.Map;
import java.util.Set;

/** An instrument, or something that instruments share facts through. */
class Item {
    final String id;
    /** Null at the top. */
    final Item parent;
    /** How many items were added before this one. */
    final int order;
    final Lifetime lifetime;

    private final Map<String, History> histories = new HashMap<>();

    Item(String id, Item parent, int order, long start, int version) {
        this.id = id;
        this.parent = parent;
        this.order = order;
        this.lifetime = new Lifetime(start, version);
    }

    /** The records of a field, which may be none. */
    History history(String field) {
        return histories.computeIfAbsent(field, f -> new History());
    }

    /** The fields that have ever had a record here. */
    Set<String> fields() {
        return histories.keySet();
    }
}
