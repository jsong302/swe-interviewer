import java.util.Comparator;
import java.util.HashMap;
import java.util.Map;

/** One side of an order book. */
class Levels {
    private final Comparator<Long> bestFirst;
    private final Map<Long, Long> sizes = new HashMap<>();

    Levels(Comparator<Long> bestFirst) {
        this.bestFirst = bestFirst;
    }

    void set(long price, long size) {
        if (size == 0) {
            sizes.remove(price);
        } else {
            sizes.put(price, size);
        }
    }

    /** Each level is a price and a size. */
    void replace(long[][] levels) {
        sizes.clear();
        for (long[] level : levels) {
            sizes.put(level[0], level[1]);
        }
    }

    void clear() {
        sizes.clear();
    }

    /** The best price and its size, or null if this side is empty. */
    Quote.Level best() {
        return sizes.keySet().stream()
                .min(bestFirst)
                .map(price -> new Quote.Level(price, sizes.get(price)))
                .orElse(null);
    }
}
