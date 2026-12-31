// stage: 3
import java.util.*;

/** Keeps the bar of every slot ready, and goes through the slots of a period. */
class PriceBars {
    private record Trade(long time, long arrived, long price, long size) {}

    private static final class Slot {
        final TreeSet<Trade> byTime = new TreeSet<>(Comparator.comparingLong(Trade::time).thenComparingLong(Trade::arrived));
        final TreeSet<Trade> byPrice = new TreeSet<>(Comparator.comparingLong(Trade::price).thenComparingLong(Trade::arrived));
        long[] bar = null;

        void refresh() {
            long volume = bar == null ? 0 : bar[4];
            bar = byTime.isEmpty()
                    ? null
                    : new long[] {byTime.first().price, byPrice.last().price, byPrice.first().price, byTime.last().price, volume};
        }
    }

    private final long slotLength;
    private final Map<Long, Trade> trades = new HashMap<>();
    private final Slot[] slots;
    private long arrived = 0;

    PriceBars(long slotLength, int slots) {
        this.slotLength = slotLength;
        this.slots = new Slot[slots];
        Arrays.setAll(this.slots, i -> new Slot());
    }

    void onTrade(long id, long time, long price, long size) {
        Trade trade = new Trade(time, arrived++, price, size);
        trades.put(id, trade);
        Slot slot = slots[(int) (time / slotLength)];
        slot.byTime.add(trade);
        slot.byPrice.add(trade);
        slot.refresh();
        slot.bar[4] += size;
    }

    boolean cancel(long id) {
        Trade trade = trades.remove(id);
        if (trade == null) return false;
        Slot slot = slots[(int) (trade.time / slotLength)];
        slot.byTime.remove(trade);
        slot.byPrice.remove(trade);
        slot.refresh();
        if (slot.bar != null) slot.bar[4] -= trade.size;
        return true;
    }

    long[] bar(int slot) { return period(slot, slot); }

    long[] period(int first, int last) {
        long[] all = null;
        for (int i = first; i <= last; i++) {
            long[] bar = slots[i].bar;
            if (bar == null) continue;
            if (all == null) {
                all = bar.clone();
                continue;
            }
            all[1] = Math.max(all[1], bar[1]);
            all[2] = Math.min(all[2], bar[2]);
            all[3] = bar[3];
            all[4] += bar[4];
        }
        return all == null ? new long[0] : all;
    }
}
