// stage: 3
import java.util.*;

class Position {
    private static final class Lot {
        final long price;
        final long penalty; // higher means a worse entry price for the direction held
        final long age;
        long shares; // still open; 0 means closed

        Lot(int side, long shares, long price, long age) {
            this.price = price;
            this.penalty = side * price;
            this.age = age;
            this.shares = shares;
        }
    }

    // Every open lot is in both queues. A lot closed through one queue stays in the
    // other with 0 shares until it reaches the front.
    private final Queue<Lot> oldest = new ArrayDeque<>();
    private final Queue<Lot> worst = new PriorityQueue<>(
            Comparator.comparingLong((Lot lot) -> lot.penalty).reversed().thenComparingLong(lot -> lot.age));

    private int side = 1; // 1 when long, -1 when short; only meaningful while shares > 0
    private long shares;
    private long cost; // sum of shares * price over the open lots
    private long opened;

    long fill(long qty, long price) {
        int fillSide = qty > 0 ? 1 : -1;
        long left = Math.abs(qty);
        long profit = 0;
        if (fillSide != side) {
            long closing = Math.min(left, shares);
            profit = close(closing, price, oldest);
            left -= closing;
        }
        if (left > 0) open(fillSide, left, price);
        return profit;
    }

    long closeWorst(long qty, long price) {
        long closing = Math.min(qty, shares), left = qty - closing;
        int turned = -side;
        long profit = close(closing, price, worst);
        if (left > 0) open(turned, left, price);
        return profit;
    }

    long openProfit(long mark) {
        return side * (shares * mark - cost);
    }

    private void open(int newSide, long qty, long price) {
        Lot lot = new Lot(newSide, qty, price, ++opened);
        side = newSide;
        shares += qty;
        cost += qty * price;
        oldest.add(lot);
        worst.add(lot);
    }

    /** Closes qty open shares, taking lots in the order of the given queue. */
    private long close(long qty, long price, Queue<Lot> order) {
        long profit = 0;
        while (qty > 0) {
            Lot lot = order.element();
            long n = Math.min(qty, lot.shares);
            profit += side * n * (price - lot.price);
            lot.shares -= n;
            shares -= n;
            cost -= n * lot.price;
            qty -= n;
            if (lot.shares == 0) order.remove();
        }
        if (shares == 0) {
            oldest.clear();
            worst.clear();
        }
        return profit;
    }
}
