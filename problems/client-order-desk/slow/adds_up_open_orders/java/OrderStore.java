import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** All orders of the day, in the order the exchange holds them. */
class OrderStore {
    private final Map<String, Order> orders = new HashMap<>();
    private final Map<String, Map<String, Order>> liveByClient = new HashMap<>();

    void add(Order order) {
        orders.put(order.id, order);
        liveOf(order.client).put(order.id, order);
    }

    Optional<Order> find(String id) {
        return Optional.ofNullable(orders.get(id));
    }

    /** Call this when an order is finished. It can still be found by id. */
    void finished(Order order) {
        liveOf(order.client).remove(order.id);
    }

    void moveToBack(Order order) {
        Map<String, Order> queue = liveOf(order.client);
        queue.remove(order.id);  // putting a key again would keep its old place
        queue.put(order.id, order);
    }

    /** The client's orders that are working at the exchange. */
    List<Order> working(String client) {
        return liveOf(client).values().stream().filter(o -> o.state() == Order.State.WORKING).toList();
    }

    /** Orders that may still be filled. */
    Collection<Order> live(String client) {
        return liveOf(client).values();
    }

    private Map<String, Order> liveOf(String client) {
        return liveByClient.computeIfAbsent(client, c -> new LinkedHashMap<>());
    }
}
