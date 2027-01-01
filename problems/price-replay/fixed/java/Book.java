import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import java.util.Queue;

/**
 * The orders of one symbol.
 *
 * <p>Orders wait in {@code onTheWay} until a bar starts after they arrive. Then they move to their side, where the one
 * that trades first is at the head. Finished and cancelled orders are dropped when they get there.
 */
class Book {
    private final Queue<Order> onTheWay = new ArrayDeque<>(); // the first one sent arrives first
    private final Map<Side, Queue<Order>> sides = new EnumMap<>(Side.class);

    Book() {
        for (Side side : Side.values()) {
            sides.put(side, new PriorityQueue<>(Order.TRADES_FIRST));
        }
    }

    void add(Order order) {
        onTheWay.add(order);
    }

    /** Lets in the orders that arrived before the bar. */
    void start(Bar bar) {
        while (!onTheWay.isEmpty() && onTheWay.peek().arrives <= bar.start()) {
            Order order = onTheWay.remove();
            sides.get(order.side).add(order);
        }
    }

    /** The order on one side that trades next in this bar, if the price allows it. Null if there is none. */
    Order first(Side side, Bar bar) {
        Queue<Order> waiting = sides.get(side);
        while (!waiting.isEmpty() && !waiting.peek().isOpen(bar)) {
            waiting.remove();
        }
        return waiting.peek();
    }

    void split(long ratio) {
        onTheWay.forEach(order -> order.split(ratio));
        for (Queue<Order> waiting : sides.values()) {
            // Rounding can make two limits equal, and then the older order goes first. So the queue is filled again.
            List<Order> orders = new ArrayList<>(waiting);
            waiting.clear();
            orders.forEach(order -> order.split(ratio));
            waiting.addAll(orders);
        }
    }
}
