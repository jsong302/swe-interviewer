// stage: 2
import java.util.*;

class SmallExchange {
    private static final class Order {
        final long id;
        final String side;
        final long price;
        long size;

        Order(long id, String side, long price, long size) {
            this.id = id;
            this.side = side;
            this.price = price;
            this.size = size;
        }
    }

    private final Map<String, TreeMap<Long, Queue<Order>>> books = Map.of("B", new TreeMap<>(), "S", new TreeMap<>());
    private final Map<Long, Order> byId = new HashMap<>();

    List<long[]> submit(long id, String side, long price, long size) {
        boolean buy = side.equals("B");
        TreeMap<Long, Queue<Order>> others = books.get(buy ? "S" : "B");
        List<long[]> trades = new ArrayList<>();
        while (size > 0 && !others.isEmpty()) {
            long best = buy ? others.firstKey() : others.lastKey();
            if (buy ? best > price : best < price) break;
            Order first = others.get(best).element();
            long traded = Math.min(size, first.size);
            trades.add(new long[] {first.id, best, traded});
            size -= traded;
            first.size -= traded;
            if (first.size == 0) cancel(first.id);
        }
        if (size > 0) {
            Order order = new Order(id, side, price, size);
            byId.put(id, order);
            books.get(side).computeIfAbsent(price, p -> new LinkedList<>()).add(order);
        }
        return trades;
    }

    long cancel(long id) {
        Order order = byId.remove(id);
        if (order == null) return 0;
        Queue<Order> line = books.get(order.side).get(order.price);
        line.remove(order);
        if (line.isEmpty()) books.get(order.side).remove(order.price);
        return order.size;
    }

    List<long[]> change(long id, long price, long size) {
        Order order = byId.get(id);
        if (order == null) return List.of();
        if (price == order.price && size <= order.size) {
            order.size = size;
            return List.of();
        }
        cancel(id);
        return submit(id, order.side, price, size);
    }
}
