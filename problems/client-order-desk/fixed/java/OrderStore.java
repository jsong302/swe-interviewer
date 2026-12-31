import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** All orders of the day, in the order the exchange holds them. */
class OrderStore {
    private final Map<String, Order> orders = new HashMap<>();
    private final Map<String, Map<String, Order>> workingByClient = new HashMap<>();

    void add(Order order) {
        orders.put(order.id, order);
        workingOf(order.client).put(order.id, order);
    }

    Optional<Order> find(String id) {
        return Optional.ofNullable(orders.get(id));
    }

    /** Call this when an order leaves the working state. It can still be found by id. */
    void notWorking(Order order) {
        workingOf(order.client).remove(order.id);
    }

    void moveToBack(Order order) {
        Map<String, Order> queue = workingOf(order.client);
        queue.remove(order.id);  // putting a key again would keep its old place
        queue.put(order.id, order);
    }

    /** The client's orders that are working at the exchange. */
    List<Order> working(String client) {
        return List.copyOf(workingOf(client).values());
    }

    private Map<String, Order> workingOf(String client) {
        return workingByClient.computeIfAbsent(client, c -> new LinkedHashMap<>());
    }
}
