// stage: 3
import java.util.*;

class MarketReplay {
    /** While an order waits, its level counts the trades. `done` is only up to date once it has left the level. */
    private static final class Order {
        final long id;
        final String side;
        final long price;
        final long size;
        long done;
        Level level;
        long finish; // it is complete when its level has traded this much

        Order(long id, String side, long price, long size) {
            this.id = id;
            this.side = side;
            this.price = price;
            this.size = size;
        }

        long rank() { return MarketReplay.rank(side, price); }

        long filled() {
            if (level == null) return done;
            long stillOpen = finish - level.traded; // more than its size while others are in front
            return Math.max(0, size - stillOpen);
        }

        void leave() {
            done = filled();
            level = null;
        }

        void complete() {
            done = size;
            level = null;
        }
    }

    /** Our orders at one price on one side, first to finish first. */
    private static final class Level {
        long traded; // everything that traded at this price since the level was made
        final TreeSet<Order> orders = new TreeSet<>(
                Comparator.comparingLong((Order o) -> o.finish).thenComparingLong(o -> o.id));
    }

    private record Arrival(long time, Order order, boolean cancel) {}

    private final long delay;
    private final Queue<Arrival> travelling = new ArrayDeque<>(); // in order of arrival
    private final Map<Long, Order> orders = new HashMap<>();
    private final Map<String, TreeMap<Long, Level>> sides = Map.of("B", new TreeMap<>(), "S", new TreeMap<>()); // by rank
    private final Map<String, Map<Long, Long>> inFront = Map.of("B", new HashMap<>(), "S", new HashMap<>()); // by price

    MarketReplay(long delay) {
        this.delay = delay;
    }

    void send(long time, long id, String side, long price, long size) {
        Order order = new Order(id, side, price, size);
        orders.put(id, order);
        travelling.add(new Arrival(time + delay, order, false));
    }

    void cancel(long time, long id) {
        travelling.add(new Arrival(time + delay, orders.get(id), true));
    }

    void waiting(long time, String side, long price, long size) {
        deliver(time);
        inFront.get(side.equals("B") ? "S" : "B").put(price, size);
    }

    List<Long> trade(long time, long price, long size) {
        deliver(time);
        List<Long> completed = new ArrayList<>();
        sides.forEach((side, levels) -> {
            long rank = rank(side, price);
            while (!levels.isEmpty() && levels.firstKey() < rank) { // the market went through these prices
                for (Order order : levels.pollFirstEntry().getValue().orders) {
                    order.complete();
                    completed.add(order.id);
                }
            }
            Level level = levels.get(rank);
            if (level == null) return;
            level.traded += size;
            while (!level.orders.isEmpty() && level.orders.first().finish <= level.traded) {
                Order order = level.orders.pollFirst();
                order.complete();
                completed.add(order.id);
            }
            if (level.orders.isEmpty()) levels.remove(rank);
        });
        Collections.sort(completed);
        return completed;
    }

    long filled(long id) {
        return orders.get(id).filled();
    }

    /** Orders and cancels that reach the market before this moment. */
    private void deliver(long time) {
        while (!travelling.isEmpty() && travelling.element().time < time) {
            Arrival arrival = travelling.remove();
            if (arrival.cancel) stop(arrival.order);
            else join(arrival.order);
        }
    }

    private void join(Order order) {
        Level level = sides.get(order.side).computeIfAbsent(order.rank(), r -> new Level());
        order.level = level;
        order.finish = level.traded + inFront.get(order.side).getOrDefault(order.price, 0L) + order.size;
        level.orders.add(order);
    }

    private void stop(Order order) {
        Level level = order.level;
        if (level == null) return;
        order.leave();
        level.orders.remove(order);
        if (level.orders.isEmpty()) sides.get(order.side).remove(order.rank());
    }

    /** Orders with a lower rank are filled earlier: high buy prices and low sell prices. */
    private static long rank(String side, long price) {
        return side.equals("B") ? -price : price;
    }
}
