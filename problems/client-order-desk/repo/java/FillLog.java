import java.util.HashMap;
import java.util.Map;

/** Recognises fills that the exchange sends again. */
class FillLog {
    private final Map<String, Integer> last = new HashMap<>();

    /** Whether this fill has not been seen before. Remembers it. */
    boolean isNew(String orderId, int number) {
        if (number <= last.getOrDefault(orderId, 0)) {
            return false;
        }
        last.put(orderId, number);
        return true;
    }
}
