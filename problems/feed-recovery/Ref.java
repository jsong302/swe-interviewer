import java.util.*;

/** Keeps the quantity of every symbol from numbered updates, and repairs gaps. */
class FeedHandler {
    private record Update(long number, String symbol, long change) {}

    private Map<String, Long> quantities = new HashMap<>();
    private long applied;  // number of the last update included in quantities
    private boolean recovering;
    private long gapCount;
    /** Updates that cannot be applied yet, lowest number first. */
    private final PriorityQueue<Update> early = new PriorityQueue<>(Comparator.comparingLong(Update::number));

    void onUpdate(long number, String symbol, long change) {
        if (number <= applied) return;
        Update update = new Update(number, symbol, change);
        if (!recovering) {
            if (number == applied + 1) {
                apply(update);
                return;
            }
            recovering = true;
            gapCount++;
        }
        early.add(update);
        catchUp();
    }

    void onSnapshot(long number, Map<String, Long> snapshot) {
        if (number <= applied) return;
        quantities = new HashMap<>(snapshot);
        applied = number;
        catchUp();
    }

    boolean isLive() {
        return !recovering;
    }

    Long quantity(String symbol) {
        if (recovering) return null;
        return quantities.getOrDefault(symbol, 0L);
    }

    long lastApplied() {
        return applied;
    }

    long gaps() {
        return gapCount;
    }

    private void apply(Update update) {
        quantities.merge(update.symbol(), update.change(), Long::sum);
        applied = update.number();
    }

    private void catchUp() {
        while (!early.isEmpty() && early.peek().number() <= applied + 1) {
            Update update = early.poll();
            // A repeat, or an update the snapshot already covers, is only thrown away.
            if (update.number() == applied + 1) apply(update);
        }
        if (early.isEmpty()) recovering = false;
    }
}
