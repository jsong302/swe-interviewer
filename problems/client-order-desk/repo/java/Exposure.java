import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** Works out how much a client could have at risk, in cents. */
class Exposure {
    private final OrderStore orders;
    private final Positions positions;
    private final Prices prices;

    Exposure(OrderStore orders, Positions positions, Prices prices) {
        this.orders = orders;
        this.positions = positions;
        this.prices = prices;
    }

    long of(String client) {
        return total(client, new HashMap<>(), new HashMap<>());
    }

    /** The exposure if the client had this many more shares open. */
    long withMore(String client, String symbol, Order.Side side, long shares) {
        Map<String, Long> buying = new HashMap<>();
        Map<String, Long> selling = new HashMap<>();
        (side == Order.Side.BUY ? buying : selling).put(symbol, shares);
        return total(client, buying, selling);
    }

    private long total(String client, Map<String, Long> buying, Map<String, Long> selling) {
        for (Order order : orders.working(client)) {
            (order.side == Order.Side.BUY ? buying : selling).merge(order.symbol, order.open(), Long::sum);
        }
        Map<String, Long> held = positions.of(client);
        Set<String> symbols = new HashSet<>(held.keySet());
        symbols.addAll(buying.keySet());
        symbols.addAll(selling.keySet());

        long total = 0;
        for (String symbol : symbols) {
            long shares = held.getOrDefault(symbol, 0L);
            long ifAllBought = Math.abs(shares + buying.getOrDefault(symbol, 0L));
            long ifAllSold = Math.abs(shares - selling.getOrDefault(symbol, 0L));
            total += Math.max(ifAllBought, ifAllSold) * prices.latest(symbol);
        }
        return total;
    }
}
