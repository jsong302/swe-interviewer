import java.util.ArrayList;
import java.util.List;

/** Every command sent to the machines, oldest first. */
class Journal {
    private final List<String> entries = new ArrayList<>();

    void started(Strategy strategy, long now) {
        entries.add(now + " START " + strategy.name);
    }

    void stopped(Strategy strategy, long now) {
        entries.add(now + " STOP " + strategy.name);
    }

    List<String> since(int count) {
        return List.copyOf(entries.subList(Math.min(count, entries.size()), entries.size()));
    }
}
