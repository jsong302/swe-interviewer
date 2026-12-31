import java.util.Map;
import java.util.TreeMap;

/** What a venue charges for each share, which depends on how many we have filled there. */
class Fees {
    /** Shares filled before a fee applies, and that fee. */
    private final TreeMap<Long, Long> tiers = new TreeMap<>();
    private long filled;

    Fees(long base) {
        tiers.put(0L, base);
    }

    /** Returns false if there is a tier for that volume already. */
    boolean addTier(long volume, long fee) {
        return tiers.putIfAbsent(volume, fee) == null;
    }

    /** The fee of the next share. */
    long current() {
        return tiers.floorEntry(filled).getValue();
    }

    /** Counts a fill and returns the fee for all of it. */
    long charge(long quantity) {
        long total = 0;
        long left = quantity;
        while (left > 0) {
            Map.Entry<Long, Long> next = tiers.higherEntry(filled);
            long part = next == null ? left : Math.min(left, next.getKey() - filled);
            total += part * current();
            filled += part;
            left -= part;
        }
        return total;
    }
}
