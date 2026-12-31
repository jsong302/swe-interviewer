// stage: 2
import java.util.*;

class VenueBook {
    record Order(long id, String firm, String side, long price, long size) {}

    final Map<Long, Order> orders = new HashMap<>();
    final Map<String, PriorityQueue<Order>> queues = Map.of(
        "B", new PriorityQueue<>(Comparator.comparingLong((Order o) -> -o.price())),
        "S", new PriorityQueue<>(Comparator.comparingLong(Order::price)));
    final Map<String, Map<Long, Long>> levels = Map.of("B", new HashMap<>(), "S", new HashMap<>());

    void add(long id, String firm, String side, long price, long size) {
        Order o = new Order(id, firm, side, price, size);
        orders.put(id, o);
        queues.get(side).add(o);
        levels.get(side).merge(price, size, Long::sum);
    }

    boolean cancel(long id) {
        Order o = orders.remove(id);
        if (o == null) return false;
        queues.get(o.side()).remove(o);
        levels.get(o.side()).merge(o.price(), -o.size(), Long::sum);
        return true;
    }

    int cancelFirm(String firm) {
        List<Long> ids = new ArrayList<>();
        for (Order o : orders.values()) if (o.firm().equals(firm)) ids.add(o.id());
        for (long id : ids) cancel(id);
        return ids.size();
    }

    long[] best(String side) {
        Order o = queues.get(side).peek();
        return o == null ? new long[0] : new long[] {o.price(), levels.get(side).get(o.price())};
    }
}
