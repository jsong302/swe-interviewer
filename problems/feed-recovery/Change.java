import java.util.*;

class RiskCheck {
    private final LimitsFile limitsFile;
    private final Map<String, Long> position = new HashMap<>();  // symbol -> shares held, negative when short
    private final Map<String, Long> open = new HashMap<>();      // symbol -> shares in open orders, sells negative
    private final Map<String, Long> last = new HashMap<>();      // symbol -> last trade price

    RiskCheck(LimitsFile limitsFile) {
        this.limitsFile = limitsFile;
    }

    void onTradePrice(String symbol, long price) {
        last.put(symbol, price);
    }

    boolean allow(String symbol, long shares, long price) {
        Limits limits = limitsFile.read();
        long openAfter = open.getOrDefault(symbol, 0L) + shares;
        long after = position.getOrDefault(symbol, 0L) + openAfter;
        if (Math.abs(after) > limits.maxPosition()) return false;
        open.put(symbol, openAfter);
        long lastPrice = last.getOrDefault(symbol, price);
        if (Math.abs(price - lastPrice) * 100 > lastPrice * limits.maxPercent()) return false;
        return true;
    }

    void onFill(String symbol, long shares) {
        position.merge(symbol, shares, Long::sum);
        open.merge(symbol, -shares, Long::sum);
    }

    void onCancel(String symbol, long shares) {
        open.merge(symbol, -shares, Long::sum);
    }
}

record Limits(long maxPosition, long maxPercent) {}

class LimitsFile {
    private final Limits limits;

    LimitsFile(Limits limits) { this.limits = limits; }

    Limits read() { return limits; }
}

class Harness {
    private final RiskCheck check;

    Harness(long maxPosition, long maxPercent) {
        check = new RiskCheck(new LimitsFile(new Limits(maxPosition, maxPercent)));
    }

    void tradePrice(String symbol, long price) { check.onTradePrice(symbol, price); }

    boolean allow(String symbol, long shares, long price) { return check.allow(symbol, shares, price); }

    void fill(String symbol, long shares) { check.onFill(symbol, shares); }

    void cancel(String symbol, long shares) { check.onCancel(symbol, shares); }
}
