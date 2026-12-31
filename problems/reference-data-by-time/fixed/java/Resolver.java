import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;

/** Works out the value of a field at a time. */
class Resolver {
    static final String SYMBOL = "symbol";

    String value(Item item, String field, long time) {
        if (!item.lifetime.covers(time)) {
            return null;
        }
        return lookUp(item, field, history -> history.at(time));
    }

    String valueAtVersion(Item item, String field, long time, int version) {
        if (!item.lifetime.covered(time, version)) {
            return null;
        }
        return lookUp(item, field, history -> history.atVersion(time, version));
    }

    /** Every field that has a value at a time, whether its own or a parent's. */
    Map<String, String> facts(Item item, long time) {
        Set<String> fields = new HashSet<>();
        for (Item source = item; source != null; source = source.parent) {
            fields.addAll(source.fields());
        }
        Map<String, String> values = new HashMap<>();
        for (String field : fields) {
            String value = value(item, field, time);
            if (value != null) {
                values.put(field, value);
            }
        }
        return values;
    }

    private static String lookUp(Item item, String field, Function<History, Fact> inForce) {
        for (Item source = item; source != null; source = field.equals(SYMBOL) ? null : source.parent) {
            Fact fact = inForce.apply(source.history(field));
            if (fact != null && fact.value() != null) {
                return fact.value();
            }
        }
        return null;
    }
}
