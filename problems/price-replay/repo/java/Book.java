import java.util.ArrayList;
import java.util.List;

/** The orders of one symbol. */
class Book {
    private final List<Order> orders = new ArrayList<>();

    void add(Order order) {
        orders.add(order);
    }

    /** The orders on one side that are open in this bar, in the order in which they trade. */
    List<Order> openOrders(Side side, Bar bar) {
        return orders.stream()
                .filter(order -> order.side == side && order.isOpen(bar))
                .sorted(Order.TRADES_FIRST)
                .toList();
    }
}
