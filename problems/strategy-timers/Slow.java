// stage: 2
import java.util.*;

class Timers {
    private record Timer(String id, long due, long number) {}

    private final PriorityQueue<Timer> queue =
            new PriorityQueue<>(Comparator.comparingLong(Timer::due).thenComparingLong(Timer::number));
    private long clock, started;

    void start(String strategy, String name, long delay) {
        cancel(strategy, name);
        queue.add(new Timer(strategy + "/" + name, clock + delay, ++started));
    }

    boolean cancel(String strategy, String name) {
        String id = strategy + "/" + name;
        return queue.removeIf(t -> t.id().equals(id));
    }

    List<String> advance(long now) {
        clock = now;
        List<String> fired = new ArrayList<>();
        while (!queue.isEmpty() && queue.peek().due() <= now) fired.add(queue.poll().id());
        return fired;
    }
}
