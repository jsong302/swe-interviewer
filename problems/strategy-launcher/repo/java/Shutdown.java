import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Stops strategies that have lost something they need. */
class Shutdown {
    private static final Comparator<Strategy> LATEST_FIRST = Comparator.comparingInt((Strategy s) -> s.order).reversed();

    private final Registry registry;
    private final Journal journal;

    Shutdown(Registry registry, Journal journal) {
        this.registry = registry;
        this.journal = journal;
    }

    List<String> stopDependents(Strategy strategy, long now) {
        List<Strategy> affected = new ArrayList<>(upDependents(strategy));
        affected.sort(LATEST_FIRST);
        for (Strategy dependent : affected) {
            dependent.stop();
            journal.stopped(dependent, now);
        }
        return affected.stream().map(s -> s.name).toList();
    }

    /** Everything that is up and relies on the strategy, directly or through others. */
    private Set<Strategy> upDependents(Strategy strategy) {
        Set<Strategy> found = new HashSet<>();
        Deque<Strategy> toVisit = new ArrayDeque<>(List.of(strategy));
        while (!toVisit.isEmpty()) {
            for (Strategy dependent : registry.dependentsOf(toVisit.pop())) {
                if (dependent.isUp() && found.add(dependent)) {
                    toVisit.push(dependent);
                }
            }
        }
        return found;
    }
}
