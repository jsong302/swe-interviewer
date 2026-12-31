import java.util.List;

/** The desk: takes requests from clients and messages from the exchange. */
class OrderDesk {
    private final OrderStore orders = new OrderStore();
    private final Positions positions = new Positions();
    private final Prices prices = new Prices();
    private final Exposure exposure = new Exposure(positions, prices);
    private final LimitCheck limits = new LimitCheck(exposure);
    private final FillLog fills = new FillLog();
    private final Journal journal = new Journal();

    // Settings and market data

    void setLimit(String client, long limit) {
        limits.set(client, limit);
    }

    void price(String symbol, long price) {
        prices.update(symbol, price);
    }

    // Requests from clients

    String submit(String id, String client, String symbol, String side, long qty) {
        if (!prices.known(symbol)) {
            return "NO_PRICE";
        }
        Order order = new Order(id, client, symbol, Order.Side.valueOf(side), qty);
        if (!limits.allows(client, symbol, order.side, qty)) {
            return "OVER_LIMIT";
        }
        orders.add(order);
        positions.open(client, symbol, order.side, qty);
        journal.write(client, "SUBMIT " + id + " " + side + " " + qty + " " + symbol);
        return "ACCEPTED";
    }

    String replace(String id, long newQty) {
        Order order = orders.find(id).orElse(null);
        if (order == null || order.state() != Order.State.WORKING) {
            return "NOT_WORKING";
        }
        if (newQty <= order.filled()) {
            return "TOO_SMALL";
        }
        long old = order.qty();
        long more = newQty - order.open();
        if (more > 0) {
            if (!limits.allows(order.client, order.symbol, order.side, more)) {
                return "OVER_LIMIT";
            }
            orders.moveToBack(order);
        }
        order.resize(order.filled() + newQty);
        positions.open(order.client, order.symbol, order.side, more);
        journal.write(order.client, "REPLACE " + id + " " + old + " " + newQty);
        return "ACCEPTED";
    }

    boolean cancel(String id) {
        Order order = orders.find(id).orElse(null);
        if (order == null || order.state() != Order.State.WORKING) {
            return false;
        }
        order.moveTo(Order.State.CANCELLING);
        orders.notWorking(order);
        journal.write(order.client, "CANCEL " + id);
        return true;
    }

    List<String> cancelAll(String client) {
        List<String> ids = working(client);
        ids.forEach(this::cancel);
        return ids;
    }

    // Messages from the exchange

    boolean filled(String id, int number, long qty) {
        Order order = orders.find(id).orElse(null);
        if (order == null || order.state() == Order.State.DONE || !fills.isNew(id, number)) {
            return false;
        }
        order.fill(qty);
        if (order.state() == Order.State.DONE) {
            orders.notWorking(order);
        }
        positions.fill(order.client, order.symbol, order.side, qty);
        journal.write(order.client, "FILL " + id + " " + qty);
        return true;
    }

    boolean cancelled(String id) {
        Order order = orders.find(id).orElse(null);
        if (order == null || order.state() == Order.State.DONE) {
            return false;
        }
        order.moveTo(Order.State.DONE);
        orders.notWorking(order);
        positions.open(order.client, order.symbol, order.side, -order.open());
        journal.write(order.client, "CANCELLED " + id);
        return true;
    }

    // Questions

    List<String> working(String client) {
        return orders.working(client).stream().map(order -> order.id).toList();
    }

    long position(String client, String symbol) {
        return positions.line(client, symbol).held();
    }

    long exposure(String client) {
        return exposure.of(client);
    }

    List<String> journal(String client, int count) {
        return journal.latest(client, count);
    }
}
