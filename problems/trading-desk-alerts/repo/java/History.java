import java.util.ArrayList;
import java.util.List;

/** The names of the alerts that have fired, in order. */
class History {
    private final List<String> names = new ArrayList<>();

    void add(String name) {
        names.add(name);
    }

    /** Everything after the first {@code count} names. */
    List<String> since(int count) {
        return List.copyOf(names.subList(Math.min(count, names.size()), names.size()));
    }
}
