import java.util.HashSet;
import java.util.Set;

/** Recognises fills that the exchange sends again. */
class FillLog {
    private final Set<Integer> seen = new HashSet<>();

    /** Whether this fill has not been seen before. Remembers it. */
    boolean isNew(String orderId, int number) {
        return seen.add(number);
    }
}
