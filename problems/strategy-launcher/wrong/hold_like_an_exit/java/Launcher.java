import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** Starts strategies in a safe order and brings them back when they die. */
class Launcher {
    private final Registry registry = new Registry();
    private final Journal journal = new Journal();
    private final Slots slots;
    private final Restarts restarts;
    private final Planner planner;
    private final Shutdown shutdown;

    Launcher(int slots, long baseDelay, long maxDelay, long stableAfter, int maxCrashes) {
        this.slots = new Slots(slots);
        this.restarts = new Restarts(baseDelay, maxDelay, stableAfter, maxCrashes);
        this.planner = new Planner(this.slots, journal);
        this.shutdown = new Shutdown(this.slots, journal);
    }

    boolean add(String name, List<String> needs) {
        Strategy strategy = registry.add(name, needs);
        if (strategy == null) {
            return false;
        }
        planner.offer(strategy);
        return true;
    }

    List<String> tick(long now) {
        return planner.startDue(now);
    }

    boolean ready(String name, long now) {
        Strategy strategy = registry.find(name);
        if (strategy == null || strategy.state() != Strategy.State.STARTING) {
            return false;
        }
        slots.giveBack();
        strategy.markReady(now);
        strategy.dependents.forEach(planner::offer);
        return true;
    }

    List<String> exited(String name, long now) {
        Strategy strategy = registry.find(name);
        if (strategy == null || !strategy.isUp()) {
            return List.of();
        }
        if (strategy.state() == Strategy.State.STARTING) {
            slots.giveBack();
        }
        restarts.crashed(strategy, now);
        planner.offer(strategy);
        return shutdown.stopDependents(strategy, now);
    }

    boolean reset(String name) {
        Strategy strategy = registry.find(name);
        if (strategy == null || strategy.state() != Strategy.State.FAILED) {
            return false;
        }
        restarts.forgive(strategy);
        planner.offer(strategy);
        return true;
    }

    List<String> hold(String name, long now) {
        Strategy strategy = registry.find(name);
        if (strategy == null || strategy.isHeld()) {
            return List.of();
        }
        List<String> stopped = new ArrayList<>(exited(name, now));
        if (strategy.state() != Strategy.State.FAILED) {
            stopped.add(name);
        }
        strategy.setHeld(true);
        return stopped;
    }

    boolean release(String name) {
        Strategy strategy = registry.find(name);
        if (strategy == null || !strategy.isHeld()) {
            return false;
        }
        strategy.setHeld(false);
        planner.offer(strategy);
        return true;
    }

    String state(String name) {
        Strategy strategy = registry.find(name);
        if (strategy == null) {
            return null;
        }
        return strategy.isHeld() ? "held" : strategy.state().name().toLowerCase(Locale.ROOT);
    }

    List<String> journal(int since) {
        return journal.since(since);
    }
}
