import java.util.ArrayList;
import java.util.List;

/** Chooses what to start. */
class Planner {
    private final Registry registry;
    private final Slots slots;
    private final Journal journal;

    Planner(Registry registry, Slots slots, Journal journal) {
        this.registry = registry;
        this.slots = slots;
        this.journal = journal;
    }

    /** Nothing to do: every tick looks at everything. */
    void offer(Strategy strategy) {}

    List<String> startDue(long now) {
        List<String> started = new ArrayList<>();
        for (Strategy strategy : registry.all()) {
            if (!slots.hasFree()) {
                break;
            }
            if (strategy.canStart(now)) {
                slots.take();
                strategy.start();
                journal.started(strategy, now);
                started.add(strategy.name);
            }
        }
        return started;
    }
}
