import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** The fills of each order. */
class Ledger {
    private record Fill(String id, long quantity, long money) {}

    private final Map<Order, List<Fill>> fills = new HashMap<>();

    /** Returns false for a fill that is already here. */
    boolean record(Child child, String fillId, long quantity) {
        List<Fill> known = fills.computeIfAbsent(child.order, order -> new ArrayList<>());
        if (known.stream().anyMatch(fill -> fill.id().equals(fillId))) {
            return false;
        }
        long money = quantity * child.order.side.afterFee(child.price, child.venue.fee());
        known.add(new Fill(fillId, quantity, money));
        return true;
    }

    long filled(Order order) {
        return fills.getOrDefault(order, List.of()).stream().mapToLong(Fill::quantity).sum();
    }

    long money(Order order) {
        return fills.getOrDefault(order, List.of()).stream().mapToLong(Fill::money).sum();
    }
}
