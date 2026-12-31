// stage: 1
import java.util.*;

/** Orders that end by themselves at a given time. Times are in milliseconds. */
class OrderDesk {
    private static final class Order {
        final long number;
        long qty;
        long endsAt;

        Order(long number, long qty, long endsAt) {
            this.number = number;
            this.qty = qty;
            this.endsAt = endsAt;
        }
    }

    private record Timer(long time, long number, String id) {}

    private final Map<String, Order> orders = new HashMap<>();
    private final PriorityQueue<Timer> timers =
            new PriorityQueue<>(Comparator.comparingLong(Timer::time).thenComparingLong(Timer::number));
    private long placed;
    private long openQty;

    boolean place(String id, long qty, long endsAt, long now) {
        if (endsAt <= now) return false;
        placed++;
        orders.put(id, new Order(placed, qty, endsAt));
        openQty += qty;
        timers.add(new Timer(endsAt, placed, id));
        return true;
    }

    boolean amend(String id, long endsAt, long now) {
        Order order = live(id, now);
        if (order == null || endsAt <= now) return false;
        if (endsAt < order.endsAt) timers.add(new Timer(endsAt, order.number, id));
        order.endsAt = endsAt;
        return true;
    }

    long fill(String id, long qty, long now) {
        Order order = live(id, now);
        if (order == null) return 0;
        long filled = Math.min(qty, order.qty);
        order.qty -= filled;
        openQty -= filled;
        if (order.qty == 0) remove(id);
        return filled;
    }

    boolean cancel(String id, long now) {
        if (live(id, now) == null) return false;
        remove(id);
        return true;
    }

    List<String> expire(long now) {
        List<String> ended = new ArrayList<>();
        while (!timers.isEmpty() && timers.peek().time() < now) {
            Timer timer = timers.poll();
            Order order = orders.get(timer.id());
            if (order == null) continue;
            if (order.endsAt > timer.time()) {
                timers.add(new Timer(order.endsAt, timer.number(), timer.id()));
                continue;
            }
            remove(timer.id());
            ended.add(timer.id());
        }
        return ended;
    }

    long openQuantity() {
        return openQty;
    }

    private Order live(String id, long now) {
        Order order = orders.get(id);
        return order != null && now < order.endsAt ? order : null;
    }

    private void remove(String id) {
        openQty -= orders.remove(id).qty;
    }
}
