// stage: 2
import java.util.*;

class StaleQuotes {
    private final long maxAge;
    private long count;
    private final Map<String, long[]> seen = new HashMap<>();

    StaleQuotes(long maxAge) { this.maxAge = maxAge; }

    void onQuote(String symbol, long time) { seen.put(symbol, new long[] {time, ++count}); }

    List<String> stale(long now) {
        List<String> out = new ArrayList<>();
        for (String s : seen.keySet()) if (now - seen.get(s)[0] > maxAge) out.add(s);
        out.sort(Comparator.comparingLong(s -> seen.get(s)[1]));
        return out;
    }

    boolean remove(String symbol) { return seen.remove(symbol) != null; }
}
