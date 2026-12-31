// stage: 3
import java.util.*;

class VenueBook {
    private record Order(String firm, String side, long price, long size) {}

    /** One side of the book: total size at each price, best price first. */
    private static final class Ladder {
        private final Comparator<Long> bestFirst;
        private final TreeMap<Long, Long> sizeAt;

        Ladder(String side) {
            bestFirst = side.equals("B") ? Comparator.reverseOrder() : Comparator.naturalOrder();
            sizeAt = new TreeMap<>(bestFirst);
        }

        /** A price whose size reaches zero is dropped. */
        void change(long price, long delta) {
            sizeAt.merge(price, delta, (a, b) -> a + b == 0 ? null : a + b);
        }

        boolean isEmpty() { return sizeAt.isEmpty(); }

        long bestPrice() { return sizeAt.firstKey(); }

        long sizeAt(long price) { return sizeAt.getOrDefault(price, 0L); }

        /** Is `price` ahead of `other` on this side? */
        boolean isBetter(long price, long other) { return bestFirst.compare(price, other) < 0; }
    }

    private static final class Side {
        final Ladder everyone;
        final Map<String, Ladder> byFirm = new HashMap<>();

        Side(String side) { everyone = new Ladder(side); }
    }

    private final Map<Long, Order> orders = new HashMap<>();
    private final Map<String, Set<Long>> idsByFirm = new HashMap<>();
    private final Map<String, Side> sides = Map.of("B", new Side("B"), "S", new Side("S"));

    void add(long id, String firm, String side, long price, long size) {
        Order order = new Order(firm, side, price, size);
        orders.put(id, order);
        idsByFirm.computeIfAbsent(firm, f -> new HashSet<>()).add(id);
        change(order, size);
    }

    boolean cancel(long id) {
        Order order = orders.remove(id);
        if (order == null) return false;
        idsByFirm.get(order.firm()).remove(id);
        change(order, -order.size());
        return true;
    }

    int cancelFirm(String firm) {
        List<Long> ids = List.copyOf(idsByFirm.getOrDefault(firm, Set.of()));
        for (long id : ids) cancel(id);
        return ids.size();
    }

    long[] best(String side) {
        Ladder ladder = sides.get(side).everyone;
        if (ladder.isEmpty()) return new long[0];
        long price = ladder.bestPrice();
        return new long[] {price, ladder.sizeAt(price)};
    }

    long[] bestWithout(String side, String firm) {
        Side book = sides.get(side);
        Long price = null;
        for (var e : book.byFirm.entrySet()) {
            Ladder ladder = e.getValue();
            if (e.getKey().equals(firm) || ladder.isEmpty()) continue;
            if (book.byFirm.containsKey(firm) && book.byFirm.get(firm).sizeAt(ladder.bestPrice()) > 0) continue;
            if (price == null || ladder.isBetter(ladder.bestPrice(), price)) price = ladder.bestPrice();
        }
        if (price == null) return new long[0];
        Ladder own = book.byFirm.get(firm);
        return new long[] {price, book.everyone.sizeAt(price) - (own == null ? 0 : own.sizeAt(price))};
    }

    private void change(Order order, long delta) {
        Side book = sides.get(order.side());
        book.everyone.change(order.price(), delta);
        book.byFirm.computeIfAbsent(order.firm(), f -> new Ladder(order.side())).change(order.price(), delta);
    }
}
