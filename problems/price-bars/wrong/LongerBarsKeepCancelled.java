// stage: 3
import java.util.*;

class PriceBars {
    private record Trade(long time, long arrived, long price, long size) {}

    private record Bar(long open, long high, long low, long close, long volume) {
        /** The bar of two stretches of time, where a comes before b. Null is a stretch without trades. */
        static Bar joined(Bar a, Bar b) {
            if (a == null) return b;
            if (b == null) return a;
            return new Bar(a.open, Math.max(a.high, b.high), Math.min(a.low, b.low), b.close, a.volume + b.volume);
        }
    }

    /** The trades of one slot that count, in two orders. */
    private static final class Slot {
        final TreeSet<Trade> byTime = new TreeSet<>(Comparator.comparingLong(Trade::time).thenComparingLong(Trade::arrived));
        final TreeSet<Trade> byPrice = new TreeSet<>(Comparator.comparingLong(Trade::price).thenComparingLong(Trade::arrived));
        long volume = 0;

        void add(Trade trade) {
            byTime.add(trade);
            byPrice.add(trade);
            volume += trade.size;
        }

        void remove(Trade trade) {
            byTime.remove(trade);
            byPrice.remove(trade);
            volume -= trade.size;
        }

        Bar bar() {
            if (byTime.isEmpty()) return null;
            return new Bar(byTime.first().price, byPrice.last().price, byPrice.first().price, byTime.last().price, volume);
        }
    }

    private final long slotLength;
    private final int leaves; // a power of two, so that node 1 is the bar of the whole day
    private final Map<Long, Trade> trades = new HashMap<>(); // id -> every trade that counts
    private final Map<Integer, Slot> bySlot = new HashMap<>();
    private final Bar[] tree; // node i joins nodes 2i and 2i+1, and slot s is at leaves + s
    private long arrived = 0;

    PriceBars(long slotLength, int slots) {
        this.slotLength = slotLength;
        leaves = slots == 1 ? 1 : 2 * Integer.highestOneBit(slots - 1);
        tree = new Bar[2 * leaves];
    }

    void onTrade(long id, long time, long price, long size) {
        Trade trade = new Trade(time, arrived++, price, size);
        trades.put(id, trade);
        int slot = slotOf(trade);
        bySlot.computeIfAbsent(slot, s -> new Slot()).add(trade);
        refresh(slot);
    }

    boolean cancel(long id) {
        Trade trade = trades.remove(id);
        if (trade == null) return false;
        int slot = slotOf(trade);
        bySlot.get(slot).remove(trade);
        tree[leaves + slot] = bySlot.get(slot).bar();
        return true;
    }

    long[] bar(int slot) { return asArray(tree[leaves + slot]); }

    long[] period(int first, int last) {
        Bar before = null, after = null; // the parts found so far, at the two ends of the period
        int left = first + leaves, right = last + leaves + 1;
        while (left < right) {
            if (left % 2 == 1) before = Bar.joined(before, tree[left++]);
            if (right % 2 == 1) after = Bar.joined(tree[--right], after);
            left /= 2;
            right /= 2;
        }
        return asArray(Bar.joined(before, after));
    }

    private int slotOf(Trade trade) { return (int) (trade.time / slotLength); }

    /** Works out the bar of this slot and every longer bar that contains it. */
    private void refresh(int slot) {
        int node = leaves + slot;
        tree[node] = bySlot.get(slot).bar();
        while (node > 1) {
            node /= 2;
            tree[node] = Bar.joined(tree[2 * node], tree[2 * node + 1]);
        }
    }

    private static long[] asArray(Bar bar) {
        return bar == null ? new long[0] : new long[] {bar.open, bar.high, bar.low, bar.close, bar.volume};
    }
}
