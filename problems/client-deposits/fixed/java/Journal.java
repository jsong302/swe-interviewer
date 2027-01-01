import java.util.ArrayList;
import java.util.List;

/** The record of the day. */
class Journal {
    private final List<String> lines = new ArrayList<>();

    void write(String line) {
        lines.add(line);
    }

    /** Everything after the first {@code count} lines. */
    List<String> since(int count) {
        return List.copyOf(lines.subList(Math.min(count, lines.size()), lines.size()));
    }
}
