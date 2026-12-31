// stage: 2
import java.util.*;

/** Keeps the four special trades of each slot, and looks through the slot when one of them is cancelled. */
class PriceBars {
    private record Trade(long time, long arrived, long price, long size, int slot) {}

    private static final Comparator<Trade> BY_TIME = Comparator.comparingLong(Trade::time).thenComparingLong(Trade::arrived);

    private static final class Slot {
        final Set<Trade> trades = new HashSet<>();
        Trade open, high, low, close;
        long volume = 0;

        void consider(Trade trade) {
            if (open == null || BY_TIME.compare(trade, open) < 0) open = trade;
            if (close == null || BY_TIME.compare(trade, close) > 0) close = trade;
            if (high == null || trade.price > high.price) high = trade;
            if (low == null || trade.price < low.price) low = trade;
        }
    }

    private final long slotLength;
    private final Map<Long, Trade> trades = new HashMap<>();
    private final Map<Integer, Slot> slots = new HashMap<>();
    private long arrived = 0;

    PriceBars(long slotLength, int slots) { this.slotLength = slotLength; }

    void onTrade(long id, long time, long price, long size) {
        Trade trade = new Trade(time, arrived++, price, size, (int) (time / slotLength));
        trades.put(id, trade);
        Slot slot = slots.computeIfAbsent(trade.slot, s -> new Slot());
        slot.trades.add(trade);
        slot.volume += size;
        slot.consider(trade);
    }

    boolean cancel(long id) {
        Trade trade = trades.remove(id);
        if (trade == null) return false;
        Slot slot = slots.get(trade.slot);
        slot.trades.remove(trade);
        slot.volume -= trade.size;
        if (trade == slot.open || trade == slot.high || trade == slot.low || trade == slot.close) {
            slot.open = slot.high = slot.low = slot.close = null;
            slot.trades.forEach(slot::consider);
        }
        return true;
    }

    long[] bar(int number) {
        Slot slot = slots.get(number);
        if (slot == null || slot.trades.isEmpty()) return new long[0];
        return new long[] {slot.open.price, slot.high.price, slot.low.price, slot.close.price, slot.volume};
    }
}
