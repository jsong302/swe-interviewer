import java.util.*;

class StaleQuotes {
    private final long maxAge;
    private final LinkedHashMap<String, Long> seen = new LinkedHashMap<>();

    StaleQuotes(long maxAge) { this.maxAge = maxAge; }

    void onQuote(String symbol, long time) { seen.remove(symbol); seen.put(symbol, time); }

    List<String> stale(long now) {
        List<String> out = new ArrayList<>();
        for (var e : seen.entrySet()) {
            if (now - e.getValue() <= maxAge) break;
            out.add(e.getKey());
        }
        return out;
    }

    boolean remove(String symbol) { return seen.remove(symbol) != null; }
}
