// stage: 3
import java.util.*;

/** Keeps the facts that have arrived. Every answer is worked out from them, so their order does not matter. */
class OrderReports {
    private final Map<Long, Long> sizes = new HashMap<>();       // id -> the size that was reported with this id
    private final Map<Long, Long> newer = new HashMap<>();       // replaced id -> an id that came later for the same order
    private final Map<Long, Long> filledTotals = new HashMap<>(); // newest id of an order -> everything it traded
    private final Set<Long> cancelledIds = new HashSet<>();      // newest ids of cancelled orders
    private final Set<Long> trades = new HashSet<>();            // numbers of the trades already counted

    void accepted(long id, long size) {
        sizes.put(newest(id), size);
    }

    void filled(long id, long trade, long size) {
        if (trades.add(trade)) filledTotals.merge(newest(id), size, Long::sum);
    }

    void cancelled(long id) {
        cancelledIds.add(newest(id));
    }

    void replaced(long oldId, long newId, long newSize) {
        if (newer.containsKey(oldId)) return; // a repeated report
        long newest = newest(newId);
        sizes.put(newest, newSize);
        newer.put(oldId, newest);
        Long filled = filledTotals.remove(oldId);
        if (filled != null) filledTotals.merge(newest, filled, Long::sum);
        if (cancelledIds.contains(oldId)) cancelledIds.add(newest);
    }

    String status(long id) {
        long newest = newest(id);
        Long size = sizes.get(newest);
        long filled = filledTotals.getOrDefault(newest, 0L);
        if (size == null) return "unknown";
        if (filled >= size) return "filled";
        if (cancelledIds.contains(newest)) return "cancelled";
        return filled > 0 ? "part filled" : "open";
    }

    long[] amounts(long id) {
        long newest = newest(id);
        long filled = filledTotals.getOrDefault(newest, 0L);
        String status = status(newest);
        boolean isOpen = status.equals("open") || status.equals("part filled");
        return new long[] {filled, isOpen ? sizes.get(newest) - filled : 0};
    }

    /** The newest known id of the order. Every id on the way then points straight to it. */
    private long newest(long id) {
        long newest = id;
        for (Long next; (next = newer.get(newest)) != null; ) newest = next;
        while (id != newest) id = newer.put(id, newest);
        return newest;
    }
}
