import java.util.Comparator;
import java.util.Map;
import java.util.TreeMap;

/** One side of an order book. */
class Levels {
    private final TreeMap<Long, Long> sizes;  // by price, the best one first

    Levels(Comparator<Long> bestFirst) {
        sizes = new TreeMap<>(bestFirst);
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
        clear();
        for (long[] level : levels) {
            sizes.put(level[0], level[1]);
        }
    }

    void clear() {
        sizes.clear();
    }

    /** The best price and its size, or null if this side is empty. */
    Quote.Level best() {
        Map.Entry<Long, Long> best = sizes.firstEntry();
        return best == null ? null : new Quote.Level(best.getKey(), best.getValue());
    }
}
