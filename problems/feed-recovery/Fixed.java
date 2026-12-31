import java.util.*;

class RiskCheck {
    private final LimitsFile limitsFile;
    private volatile Limits limits;
    private final Map<String, Long> position = new HashMap<>();   // symbol -> shares held, negative when short
    private final Map<String, Long> openBuys = new HashMap<>();   // symbol -> shares in open buy orders
    private final Map<String, Long> openSells = new HashMap<>();  // the same for sells, as a negative number
    private final Map<String, Long> last = new HashMap<>();       // symbol -> last trade price

    RiskCheck(LimitsFile limitsFile) {
        this.limitsFile = limitsFile;
        this.limits = limitsFile.read();
    }

    /** Runs every 30 seconds, away from the thread that sends orders. */
    void onTimer() {
        limits = limitsFile.read();
    }

    void onTradePrice(String symbol, long price) {
        last.put(symbol, price);
    }

    boolean allow(String symbol, long shares, long price) {
        Limits now = limits;
        Long lastPrice = last.get(symbol);
        if (lastPrice == null || Math.abs(price - lastPrice) * 100 > lastPrice * now.maxPercent()) return false;
        Map<String, Long> side = side(shares);
        long openAfter = side.getOrDefault(symbol, 0L) + shares;
        // The worst case: every open order on this side fills, and none on the other.
        if (Math.abs(position.getOrDefault(symbol, 0L) + openAfter) > now.maxPosition()) return false;
        side.put(symbol, openAfter);
        return true;
    }

    void onFill(String symbol, long shares) {
        position.merge(symbol, shares, Long::sum);
        side(shares).merge(symbol, -shares, Long::sum);
    }

    void onCancel(String symbol, long shares) {
        side(shares).merge(symbol, -shares, Long::sum);
    }

    private Map<String, Long> side(long shares) {
        return shares > 0 ? openBuys : openSells;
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
