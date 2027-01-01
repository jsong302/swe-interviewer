import java.util.Comparator;
import java.util.OptionalLong;

/** One order of the strategy and what has become of it. */
class Order {
    /** The order in which the orders on one side trade. */
    static final Comparator<Order> TRADES_FIRST =
            Comparator.comparing((Order order) -> !order.isMarket())
                    .thenComparingLong(order -> order.isMarket() ? 0 : -order.side.sign * order.limit)
                    .thenComparingInt(order -> order.number);

    final int number;
    final Side side;
    final long arrives;
    private long quantity;
    private Long limit; // null for a market order
    private Long cancelled; // when the cancel arrives, or null
    private long traded;
    private long fee;

    Order(int number, Side side, long quantity, Long limit, long arrives) {
        this.number = number;
        this.side = side;
        this.quantity = quantity;
        this.limit = limit;
        this.arrives = arrives;
    }

    boolean isMarket() {
        return limit == null;
    }

    long left() {
        return quantity - traded;
    }

    long traded() {
        return traded;
    }

    void trade(long shares) {
        traded += shares;
    }

    long fee() {
        return fee;
    }

    void addFee(long money) {
        fee += money;
    }

    /** Returns false if there is nothing left to cancel or a cancel was sent before. */
    boolean cancel(long time) {
        if (left() == 0 || cancelled != null) {
            return false;
        }
        cancelled = time;
        return true;
    }

    /** Whether it can trade in this bar, if the price allows it. */
    boolean isOpen(Bar bar) {
        return left() > 0 && arrives <= bar.start() && (cancelled == null || bar.start() < cancelled);
    }

    /** The price it trades at in this bar, or empty if the prices do not reach its limit. */
    OptionalLong priceIn(Bar bar) {
        if (isMarket()) {
            return OptionalLong.of(bar.first());
        }
        if (side == Side.BUY) {
            return bar.low() < limit ? OptionalLong.of(Math.min(bar.first(), limit)) : OptionalLong.empty();
        }
        return bar.high() > limit ? OptionalLong.of(Math.max(bar.first(), limit)) : OptionalLong.empty();
    }

    /** Changes what is still to trade into new shares. What has traded stays as it was. */
    void split(long ratio) {
        quantity = traded + left() * ratio;
        if (!isMarket()) {
            // Down for a buyer and up for a seller, so that the limit never gets worse.
            limit = side == Side.BUY ? Math.floorDiv(limit, ratio) : -Math.floorDiv(-limit, ratio);
        }
    }
}
