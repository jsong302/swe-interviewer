// stage: 3
import java.util.*;

class OrderReports {
    /** One order. All its ids lead to the same object. */
    private static final class Order {
        final List<Long> ids = new ArrayList<>();
        Long size;
        long filled;
        boolean cancelled;
    }

    private final Map<Long, Order> byId = new HashMap<>();
    private final Set<Long> replacedIds = new HashSet<>();
    private final Set<Long> trades = new HashSet<>();

    private Order order(long id) {
        return byId.computeIfAbsent(id, i -> {
            Order order = new Order();
            order.ids.add(i);
            return order;
        });
    }

    void accepted(long id, long size) {
        if (!replacedIds.contains(id)) order(id).size = size;
    }

    void filled(long id, long trade, long size) {
        if (trades.add(trade)) order(id).filled += size;
    }

    void cancelled(long id) {
        order(id).cancelled = true;
    }

    void replaced(long oldId, long newId, long newSize) {
        if (!replacedIds.add(oldId)) return;
        Order old = order(oldId);
        Order order = order(newId);
        if (!replacedIds.contains(newId)) order.size = newSize;
        order.filled += old.filled;
        order.cancelled |= old.cancelled;
        for (long id : old.ids) {
            order.ids.add(id);
            byId.put(id, order);
        }
    }

    String status(long id) {
        Order order = byId.get(id);
        if (order == null || order.size == null) return "unknown";
        if (order.filled >= order.size) return "filled";
        if (order.cancelled) return "cancelled";
        return order.filled > 0 ? "part filled" : "open";
    }

    long[] amounts(long id) {
        Order order = byId.get(id);
        if (order == null) return new long[] {0, 0};
        boolean isOpen = order.size != null && !order.cancelled && order.filled < order.size;
        return new long[] {order.filled, isOpen ? order.size - order.filled : 0};
    }
}
