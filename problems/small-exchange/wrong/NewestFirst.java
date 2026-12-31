// stage: 1
import java.util.*;

class SmallExchange {
    private static final class Order {
        final long id;
        final String side;
        final long price;
        final long show; // most that may be visible at one time
        long left;       // everything still to trade, visible or not
        long visible;    // the part that stands in line now

        Order(long id, String side, long price, long show, long left) {
            this.id = id;
            this.side = side;
            this.price = price;
            this.show = show;
            this.left = left;
        }

        long rank() { return SmallExchange.rank(side, price); }
    }

    /** For each side, one line of orders per price: best price first, then longest waiting first. */
    private final Map<String, TreeMap<Long, LinkedHashMap<Long, Order>>> sides =
            Map.of("B", new TreeMap<>(), "S", new TreeMap<>());
    private final Map<Long, Order> waiting = new HashMap<>();

    List<long[]> submit(long id, String side, long price, long size) {
        return submitPart(id, side, price, size, Long.MAX_VALUE);
    }

    List<long[]> submitPart(long id, String side, long price, long size, long show) {
        String otherSide = side.equals("B") ? "S" : "B";
        var others = sides.get(otherSide);
        long worstRank = rank(otherSide, price);
        List<long[]> trades = new ArrayList<>();
        long left = size;
        while (left > 0 && !others.isEmpty() && others.firstKey() <= worstRank) {
            Order first = others.firstEntry().getValue().values().stream().reduce((a, b) -> b).get();
            long traded = Math.min(left, first.visible);
            trades.add(new long[] {first.id, first.price, traded});
            left -= traded;
            take(first, traded);
        }
        if (left > 0) {
            Order order = new Order(id, side, price, show, left);
            waiting.put(id, order);
            joinLine(order);
        }
        return trades;
    }

    long cancel(long id) {
        Order order = waiting.remove(id);
        if (order == null) return 0;
        leaveLine(order);
        return order.left;
    }

    List<long[]> change(long id, long price, long size) {
        Order order = waiting.get(id);
        if (order == null) return List.of();
        if (price == order.price && size <= order.left) {
            order.left = size;
            order.visible = Math.min(order.visible, size);
            return List.of();
        }
        cancel(id);
        return submitPart(id, order.side, price, size, order.show);
    }

    private void take(Order order, long traded) {
        order.left -= traded;
        order.visible -= traded;
        if (order.visible > 0) return;
        leaveLine(order);
        if (order.left > 0) joinLine(order); // the next part starts at the back
        else waiting.remove(order.id);
    }

    private void joinLine(Order order) {
        order.visible = Math.min(order.show, order.left);
        sides.get(order.side).computeIfAbsent(order.rank(), r -> new LinkedHashMap<>()).put(order.id, order);
    }

    private void leaveLine(Order order) {
        var lines = sides.get(order.side);
        var line = lines.get(order.rank());
        line.remove(order.id);
        if (line.isEmpty()) lines.remove(order.rank());
    }

    /** Orders with the lowest rank trade first. */
    private static long rank(String side, long price) {
        return side.equals("B") ? -price : price;
    }
}
