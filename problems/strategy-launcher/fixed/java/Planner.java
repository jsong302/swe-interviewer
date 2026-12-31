import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.PriorityQueue;
import java.util.TreeSet;

/**
 * Chooses what to start. A strategy is offered each time the last thing but a delay or a slot stops blocking it. It
 * moves from {@code delayed} to {@code due} when its delay is over. An offer can go stale while it waits, so it is
 * checked again before the start.
 */
class Planner {
    private record Offer(long startAt, Strategy strategy) {}

    private final PriorityQueue<Offer> delayed = new PriorityQueue<>(Comparator.comparingLong(Offer::startAt));
    private final TreeSet<Strategy> due = new TreeSet<>(Comparator.comparingInt((Strategy s) -> s.order));
    private final Slots slots;
    private final Journal journal;

    Planner(Slots slots, Journal journal) {
        this.slots = slots;
        this.journal = journal;
    }

    void offer(Strategy strategy) {
        if (strategy.mayRun()) {
            delayed.add(new Offer(strategy.retryAt(), strategy));
        }
    }

    List<String> startDue(long now) {
        while (!delayed.isEmpty() && delayed.peek().startAt() <= now) {
            due.add(delayed.poll().strategy());
        }
        List<String> started = new ArrayList<>();
        while (!due.isEmpty() && slots.hasFree()) {
            Strategy strategy = due.pollFirst();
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
