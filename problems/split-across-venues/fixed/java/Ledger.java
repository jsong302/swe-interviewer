import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** The fills of each order. */
class Ledger {
    /** A fill id means nothing without its venue. */
    private record FillKey(Venue venue, String fillId) {}

    private final Set<FillKey> seen = new HashSet<>();
    private final Map<Order, Long> filled = new HashMap<>();
    private final Map<Order, Long> money = new HashMap<>();

    /** Returns false for a fill that is already here. Fees are charged once, when a fill is first seen. */
    boolean record(Child child, String fillId, long quantity) {
        if (!seen.add(new FillKey(child.venue, fillId))) {
            return false;
        }
        long fee = child.venue.fees.charge(quantity);
        filled.merge(child.order, quantity, Long::sum);
        money.merge(child.order, child.order.side.afterFee(quantity * child.price, fee), Long::sum);
        return true;
    }

    long filled(Order order) {
        return filled.getOrDefault(order, 0L);
    }

    long money(Order order) {
        return money.getOrDefault(order, 0L);
    }
}
