import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/**
 * Works out the value of a field at a time. Systems ask for the same few facts all day, so answers are remembered
 * until the field changes.
 */
class Resolver {
    static final String SYMBOL = "symbol";

    private record Question(Item item, String field) {}

    private final Map<Question, Map<Long, String>> remembered = new HashMap<>();

    String value(Item item, String field, long time) {
        if (!item.lifetime.covers(time)) {
            return null;
        }
        Map<Long, String> answers = remembered.computeIfAbsent(new Question(item, field), q -> new HashMap<>());
        if (!answers.containsKey(time)) {
            answers.put(time, lookUp(item, field, time));
        }
        return answers.get(time);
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

    /** Must be called after each change to an item's records. */
    void changed(Item item, String field) {
        remembered.remove(new Question(item, field));
    }

    private static String lookUp(Item item, String field, long time) {
        for (Item source = item; source != null; source = field.equals(SYMBOL) ? null : source.parent) {
            Fact fact = source.history(field).at(time);
            if (fact != null && fact.value() != null) {
                return fact.value();
            }
        }
        return null;
    }
}
