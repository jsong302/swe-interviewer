import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/** Keeps every client below a fixed number of open orders. */
class OpenOrders {
    private static final int MOST = 100;

    private final Map<String, Integer> counts = new ConcurrentHashMap<>();
    private final Map<String, Set<Long>> ids = new ConcurrentHashMap<>();

    /** Returns false if the client has too many open orders. */
    boolean tryOpen(String client, long orderId) {
        int count = counts.getOrDefault(client, 0);
        if (count >= MOST) {
            return false;
        }
        counts.put(client, count + 1);
        ids.computeIfAbsent(client, c -> new HashSet<>()).add(orderId);
        return true;
    }

    /** Called once for each order that was opened. */
    void close(String client, long orderId) {
        ids.get(client).remove(orderId);
        int count = counts.get(client);
        if (count == 1) {
            counts.remove(client);
        } else {
            counts.put(client, count - 1);
        }
    }
}
