import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** All orders of the day, in the order the exchange holds them. */
class OrderStore {
    private final Map<String, Order> orders = new LinkedHashMap<>();

    void add(Order order) {
        orders.put(order.id, order);
    }

    Optional<Order> find(String id) {
        return Optional.ofNullable(orders.get(id));
    }

    /** The client's orders that are working at the exchange. */
    List<Order> working(String client) {
        return orders.values().stream()
                .filter(o -> o.client.equals(client) && o.state() == Order.State.WORKING)
                .toList();
    }
}
