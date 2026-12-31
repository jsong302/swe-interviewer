// stage: 1
import java.util.*;

class MarketReplay {
    private static final class Order {
        final long id, arrives, price, size;
        final boolean buy;
        long filled;

        Order(long id, long arrives, boolean buy, long price, long size) {
            this.id = id;
            this.arrives = arrives;
            this.buy = buy;
            this.price = price;
            this.size = size;
        }
    }

    private record Cancel(long arrives, Order order) {}

    private final long delay;
    private final Map<Long, Order> orders = new HashMap<>();
    private final Queue<Order> sent = new ArrayDeque<>();
    private final Queue<Cancel> cancels = new ArrayDeque<>();
    private final Set<Order> live = new LinkedHashSet<>();

    MarketReplay(long delay) {
        this.delay = delay;
    }

    void send(long time, long id, String side, long price, long size) {
        Order order = new Order(id, time + delay, side.equals("B"), price, size);
        orders.put(id, order);
        sent.add(order);
    }

    void cancel(long time, long id) {
        cancels.add(new Cancel(time + delay, orders.get(id)));
    }

    List<Long> trade(long time, long price, long size) {
        while (!sent.isEmpty() && sent.peek().arrives < time) live.add(sent.remove());
        while (!cancels.isEmpty() && cancels.peek().arrives < time) live.remove(cancels.remove().order);
        List<Long> completed = new ArrayList<>();
        for (Iterator<Order> it = live.iterator(); it.hasNext(); ) {
            Order order = it.next();
            if (price == order.price) order.filled = Math.min(order.size, order.filled + size);
            else if (order.buy ? price < order.price : price > order.price) order.filled = Math.min(order.size, order.filled + size);
            if (order.filled == order.size) {
                completed.add(order.id);
                it.remove();
            }
        }
        Collections.sort(completed);
        return completed;
    }

    long filled(long id) {
        return orders.get(id).filled;
    }
}
