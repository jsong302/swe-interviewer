import java.util.*;

/** The buy orders that wait for a seller, in the order in which they are served. */
class WaitingBuyOrders {
    private record Order(int id, int price, int time) {}

    private final Map<Integer, Order> byId = new HashMap<>();
    private final TreeSet<Order> orders = new TreeSet<>(Comparator
            .comparingInt(Order::price).reversed()
            .thenComparingInt(Order::time)
            .thenComparingInt(Order::id)); // no two orders compare as equal

    void add(int id, int price, int time) {
        Order order = new Order(id, price, time);
        byId.put(id, order);
        orders.add(order);
    }

    boolean cancel(int id) {
        Order order = byId.remove(id);
        return order != null && orders.remove(order);
    }

    boolean reprice(int id, int price, int time) {
        if (!cancel(id)) return false;
        add(id, price, time);
        return true;
    }

    List<Integer> ids() {
        return orders.stream().map(Order::id).toList();
    }
}
