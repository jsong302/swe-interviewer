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
        long increase = exposure.increase(client, symbol, side, shares);
        return increase <= 0 || exposure.of(client) + increase <= limits.getOrDefault(client, 0L);
    }
}
