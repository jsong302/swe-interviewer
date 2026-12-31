// stage: 3
import java.util.*;

class Timers {
    /** A running timer. Its due time is on its strategy's private clock. */
    private record Timer(String name, long due, long number) {}

    /** One strategy's timers, on a private clock that stops while it is paused. */
    private static final class Strategy {
        final String name;
        final Map<String, Timer> byName = new HashMap<>();
        final TreeSet<Timer> byDue =
                new TreeSet<>(Comparator.comparingLong(Timer::due).thenComparingLong(Timer::number));
        boolean paused;
        long pausedAt; // shared time of the pause
        long behind; // how far the private clock is behind the shared one

        Strategy(String name) { this.name = name; }

        long privateTime(long clock) { return (paused ? pausedAt : clock) - behind; }

        boolean canFire() { return !paused && !byDue.isEmpty(); }

        long nextDue() { return byDue.first().due() + behind; }

        long nextNumber() { return byDue.first().number(); }

        void add(Timer timer) {
            remove(timer.name());
            byName.put(timer.name(), timer);
            byDue.add(timer);
        }

        boolean remove(String timer) {
            Timer old = byName.remove(timer);
            return old != null && byDue.remove(old);
        }
    }

    private final Map<String, Strategy> strategies = new HashMap<>();
    // Strategies that can fire, the one with the next timer first. The order depends on
    // a strategy's state, so a strategy must be taken out before it changes: see change().
    private final TreeSet<Strategy> nextUp =
            new TreeSet<>(Comparator.comparingLong(Strategy::nextDue).thenComparingLong(Strategy::nextNumber));
    private long clock;
    private long started;

    void start(String strategy, String name, long delay) {
        Strategy s = strategy(strategy);
        Timer timer = new Timer(name, s.privateTime(clock) + delay, ++started);
        change(s, () -> s.add(timer));
    }

    boolean cancel(String strategy, String name) {
        Strategy s = strategy(strategy);
        boolean found = s.byName.containsKey(name);
        if (found) change(s, () -> s.remove(name));
        return found;
    }

    void pause(String strategy) {
        Strategy s = strategy(strategy);
        if (s.paused) return;
        change(s, () -> {
            s.paused = true;
            s.pausedAt = clock;
        });
    }

    void resume(String strategy) {
        Strategy s = strategy(strategy);
        if (!s.paused) return;
        change(s, () -> {
            s.paused = false;
            s.behind += clock - s.pausedAt;
        });
    }

    List<String> advance(long now) {
        clock = now;
        List<String> fired = new ArrayList<>();
        for (Strategy s : List.copyOf(nextUp)) {
            while (s.canFire() && s.nextDue() <= now) {
                String timer = s.byDue.first().name();
                change(s, () -> s.remove(timer));
                fired.add(s.name + "/" + timer);
            }
        }
        while (!nextUp.isEmpty() && nextUp.first().nextDue() <= now) {
            Strategy s = nextUp.first();
            String timer = s.byDue.first().name();
            change(s, () -> s.remove(timer));
            fired.add(s.name + "/" + timer);
        }
        return fired;
    }

    private Strategy strategy(String name) {
        return strategies.computeIfAbsent(name, Strategy::new);
    }

    private void change(Strategy s, Runnable edit) {
        if (s.canFire()) nextUp.remove(s);
        edit.run();
        if (s.canFire()) nextUp.add(s);
    }
}
