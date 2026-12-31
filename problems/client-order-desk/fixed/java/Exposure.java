import java.util.Map;

/** Works out how much a client could have at risk, in cents. */
class Exposure {
    private final Positions positions;
    private final Prices prices;

    Exposure(Positions positions, Prices prices) {
        this.positions = positions;
        this.prices = prices;
    }

    long of(String client) {
        // Prices move all the time, so only the share counts are kept up to date, never this sum.
        long total = 0;
        for (Map.Entry<String, Positions.Line> entry : positions.of(client).entrySet()) {
            total += entry.getValue().worst() * prices.latest(entry.getKey());
        }
        return total;
    }

    /** How much the exposure would grow if the client had this many more shares open. */
    long increase(String client, String symbol, Order.Side side, long shares) {
        Positions.Line now = positions.line(client, symbol);
        return (now.open(side, shares).worst() - now.worst()) * prices.latest(symbol);
    }
}
