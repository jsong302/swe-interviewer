import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** Recognises fills that the exchange sends again. */
class FillLog {
    private final Map<String, Set<Integer>> seen = new HashMap<>();

    /** Whether this fill has not been seen before. Remembers it. */
    boolean isNew(String orderId, int number) {
        return seen.computeIfAbsent(orderId, id -> new HashSet<>()).add(number);
    }
}
