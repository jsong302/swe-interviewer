import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Stops strategies that have lost something they need, or that an operator holds. */
class Shutdown {
    private static final Comparator<Strategy> LATEST_FIRST = Comparator.comparingInt((Strategy s) -> s.order).reversed();

    private final Registry registry;
    private final Slots slots;
    private final Journal journal;

    Shutdown(Registry registry, Slots slots, Journal journal) {
        this.registry = registry;
        this.slots = slots;
        this.journal = journal;
    }

    List<String> stopDependents(Strategy strategy, long now) {
        return stopAll(upDependents(strategy), now);
    }

    List<String> stopWithDependents(Strategy strategy, long now) {
        if (!strategy.isUp()) {
            return List.of();
        }
        Set<Strategy> affected = upDependents(strategy);
        affected.add(strategy);
        return stopAll(affected, now);
    }

    private List<String> stopAll(Set<Strategy> affected, long now) {
        List<Strategy> latestFirst = new ArrayList<>(affected);
        latestFirst.sort(LATEST_FIRST);
        for (Strategy strategy : latestFirst) {
            if (strategy.state() == Strategy.State.STARTING) {
                slots.giveBack();
            }
            strategy.stop();
            journal.stopped(strategy, now);
        }
        return latestFirst.stream().map(s -> s.name).toList();
    }

    /**
     * Everything that is up and relies on the strategy, directly or through others. What is up has all its needs up,
     * so the search never has to pass through something that is down.
     */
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
