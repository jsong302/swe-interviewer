import java.util.HashMap;
import java.util.Map;

/** Facts about instruments, at any moment. */
class Catalog {
    private final Map<String, Item> items = new HashMap<>();
    private final Resolver resolver = new Resolver();
    private final Symbols symbols = new Symbols();
    private int version;

    boolean add(String id, String parent, long start) {
        if (items.containsKey(id) || (parent != null && !items.containsKey(parent))) {
            return false;
        }
        version++;
        items.put(id, new Item(id, items.get(parent), items.size(), start, version));
        return true;
    }

    boolean end(String id, Long time) {
        Item item = items.get(id);
        if (item == null) {
            return false;
        }
        version++;
        item.lifetime.endAt(time, version);
        return true;
    }

    boolean load(String id, String field, long time, String value, int revision) {
        if (!accept(id, field, new Fact(time, value, revision, version + 1, false))) {
            return false;
        }
        if (field.equals(Resolver.SYMBOL) && value != null) {
            symbols.note(value, items.get(id));
        }
        return true;
    }

    boolean withdraw(String id, String field, long time, int revision) {
        return accept(id, field, new Fact(time, null, revision, version + 1, true));
    }

    int version() {
        return version;
    }

    String value(String id, String field, long time) {
        Item item = items.get(id);
        return item == null ? null : resolver.value(item, field, time);
    }

    String valueAtVersion(String id, String field, long time, int version) {
        Item item = items.get(id);
        return item == null ? null : resolver.valueAtVersion(item, field, time, version);
    }

    Map<String, String> facts(String id, long time) {
        Item item = items.get(id);
        return item == null ? Map.of() : resolver.facts(item, time);
    }

    String find(String symbol, long time) {
        Item item = symbols.find(symbol, time);
        return item == null ? null : item.id;
    }

    private boolean accept(String id, String field, Fact fact) {
        Item item = items.get(id);
        if (item == null || !item.history(field).accept(fact)) {
            return false;
        }
        version = fact.version();
        resolver.changed(item, field);
        return true;
    }
}
