import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

/** Changes that arrived before the trade they belong to. */
class EarlyChanges {
    record Change(int version, boolean isCancel, long qty, long price) {
        static Change amendment(int version, long qty, long price) {
            return new Change(version, false, qty, price);
        }

        static Change cancel(int version) {
            return new Change(version, true, 0, 0);
        }
    }

    private final Map<String, Change> latest = new HashMap<>();

    void keep(String tradeId, Change change) {
        latest.merge(tradeId, change, (kept, added) -> added.version() > kept.version() ? added : kept);
    }

    /** The latest change for this trade, if there is one. It is not kept any longer. */
    Optional<Change> take(String tradeId) {
        return Optional.ofNullable(latest.remove(tradeId));
    }
}
