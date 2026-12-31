import java.util.HashMap;
import java.util.Map;

/** The latest price of each symbol, in cents. */
class Prices {
    private final Map<String, Long> latest = new HashMap<>();

    void update(String symbol, long price) {
        latest.put(symbol, price);
    }

    boolean known(String symbol) {
        return latest.containsKey(symbol);
    }

    long latest(String symbol) {
        return latest.get(symbol);
    }
}
