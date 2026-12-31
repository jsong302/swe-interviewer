import java.util.HashMap;
import java.util.Map;

/** Shares each client holds in each symbol. Below zero means sold short. */
class Positions {
    private final Map<String, Map<String, Long>> held = new HashMap<>();

    void add(String client, String symbol, long shares) {
        held.computeIfAbsent(client, c -> new HashMap<>()).merge(symbol, shares, Long::sum);
    }

    /** Every symbol the client has traded today, with the shares held. */
    Map<String, Long> of(String client) {
        return held.getOrDefault(client, Map.of());
    }

    long get(String client, String symbol) {
        return of(client).getOrDefault(symbol, 0L);
    }
}
