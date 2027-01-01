import java.util.HashMap;
import java.util.Map;

/** The cash, the shares and the costs of the strategy. */
class Account {
    private final Map<String, Long> shares = new HashMap<>();
    private final Map<String, Long> values = new HashMap<>();
    private long cash;
    private long costs;
    private long value; // the sum of all values

    Account(long cash) {
        this.cash = cash;
    }

    void trade(String symbol, Side side, long quantity, long price, long fee) {
        shares.merge(symbol, side.sign * quantity, Long::sum);
        cash -= side.sign * quantity * price + fee;
        costs += fee;
    }

    /** Values the shares of a symbol at a new price. */
    void mark(String symbol, long price) {
        long now = shares(symbol) * price;
        Long before = values.put(symbol, now);
        value += now - (before == null ? 0 : before);
    }

    /** More shares, worth the same together until the next price. */
    void split(String symbol, long ratio) {
        shares.computeIfPresent(symbol, (s, held) -> held * ratio);
    }

    long shares(String symbol) {
        return shares.getOrDefault(symbol, 0L);
    }

    long cash() {
        return cash;
    }

    long costs() {
        return costs;
    }

    /** What all shares are worth. */
    long value() {
        return value;
    }
}
