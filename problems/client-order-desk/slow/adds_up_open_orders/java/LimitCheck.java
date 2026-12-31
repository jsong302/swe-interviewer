import java.util.HashMap;
import java.util.Map;

/** Decides whether a client may add shares to the market. */
class LimitCheck {
    private final Exposure exposure;
    private final Map<String, Long> limits = new HashMap<>();

    LimitCheck(Exposure exposure) {
        this.exposure = exposure;
    }

    void set(String client, long limit) {
        limits.put(client, limit);
    }

    boolean allows(String client, String symbol, Order.Side side, long shares) {
        long after = exposure.withMore(client, symbol, side, shares);
        return after <= limits.getOrDefault(client, 0L) || after <= exposure.of(client);
    }
}
