// stage: 2
import java.util.*;

/** Keeps the trades of each slot and works out a bar when somebody asks. */
class PriceBars {
    private record Trade(long time, long price, long size) {}

    private final long slotLength;
    private final Map<Integer, Map<Long, Trade>> slots = new HashMap<>(); // the trades of a slot, in order of arrival
    private final Map<Long, Integer> slotOf = new HashMap<>();

    PriceBars(long slotLength, int slots) { this.slotLength = slotLength; }

    void onTrade(long id, long time, long price, long size) {
        int slot = (int) (time / slotLength);
        slotOf.put(id, slot);
        slots.computeIfAbsent(slot, s -> new LinkedHashMap<>()).put(id, new Trade(time, price, size));
    }

    boolean cancel(long id) {
        Integer slot = slotOf.remove(id);
        return slot != null && slots.get(slot).remove(id) != null;
    }

    long[] bar(int slot) {
        Trade first = null, last = null;
        long high = Long.MIN_VALUE, low = Long.MAX_VALUE, volume = 0;
        for (Trade trade : slots.getOrDefault(slot, Map.of()).values()) {
            if (first == null || trade.time < first.time) first = trade;
            if (last == null || trade.time >= last.time) last = trade;
            high = Math.max(high, trade.price);
            low = Math.min(low, trade.price);
            volume += trade.size;
        }
        return first == null ? new long[0] : new long[] {first.price, high, low, last.price, volume};
    }
}
