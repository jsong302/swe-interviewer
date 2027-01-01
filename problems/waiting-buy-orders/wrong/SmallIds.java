// stage: 1
import java.util.*;

/** The buy orders that wait for a seller, in the order in which they are served. */
class WaitingBuyOrders {
    private static final class Order {
        final int id;
        int price;
        int time;

        Order(int id, int price, int time) {
            this.id = id;
            this.price = price;
            this.time = time;
        }
    }

    private final Map<Integer, Order> byId = new HashMap<>();
    private final TreeSet<Order> orders = new TreeSet<>(Comparator
            .comparingInt((Order order) -> order.price).reversed()
            .thenComparingInt(order -> order.time)
            .thenComparingInt(order -> order.id));

    void add(int id, int price, int time) {
        Order order = new Order(id, price, time);
        byId.put(id, order);
        orders.add(order);
    }

    boolean cancel(int id) {
        Integer wanted = id;
        for (Integer known : byId.keySet()) {
            if (known == wanted) return orders.remove(byId.remove(id));
        }
        return false;
    }

    boolean reprice(int id, int price, int time) {
        Order order = byId.get(id);
        if (order == null) return false;
        orders.remove(order);
        order.price = price;
        order.time = time;
        orders.add(order);
        return true;
    }

    List<Integer> ids() {
        List<Integer> out = new ArrayList<>();
        for (Order order : orders) out.add(order.id);
        return out;
    }
}
