import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

/** The trades that count, by id. */
class TradeStore {
    private final Map<String, Trade> trades = new HashMap<>();

    Optional<Trade> find(String id) {
        return Optional.ofNullable(trades.get(id));
    }

    /** Adds a trade, or replaces an earlier version of it. */
    void put(Trade trade) {
        trades.put(trade.id(), trade);
    }

    void remove(String id) {
        trades.remove(id);
    }
}
