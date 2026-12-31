import java.util.LinkedHashMap;
import java.util.Map;

/** Facts about instruments, at any moment. */
class Catalog {
    private final Map<String, Item> items = new LinkedHashMap<>();
    private final Resolver resolver = new Resolver();
    private final Symbols symbols = new Symbols(items.values());

    boolean add(String id, String parent, long start) {
        if (items.containsKey(id) || (parent != null && !items.containsKey(parent))) {
            return false;
        }
        items.put(id, new Item(id, items.get(parent), items.size(), start));
        return true;
    }

    boolean end(String id, Long time) {
        Item item = items.get(id);
        if (item == null) {
            return false;
        }
        item.lifetime.endAt(time);
        return true;
    }

    boolean load(String id, String field, long time, String value, int revision) {
        Item item = items.get(id);
        if (item == null || !item.history(field).load(new Fact(time, value, revision))) {
            return false;
        }
        resolver.changed(item, field);
        return true;
    }

    boolean withdraw(String id, String field, long time, int revision) {
        Item item = items.get(id);
        if (item == null || !item.history(field).withdraw(time, revision)) {
            return false;
        }
        resolver.changed(item, field);
        return true;
    }

    String value(String id, String field, long time) {
        Item item = items.get(id);
        return item == null ? null : resolver.value(item, field, time);
    }

    Map<String, String> facts(String id, long time) {
        Item item = items.get(id);
        return item == null ? Map.of() : resolver.facts(item, time);
    }

    String find(String symbol, long time) {
        Item item = symbols.find(symbol, time);
        return item == null ? null : item.id;
    }
}
