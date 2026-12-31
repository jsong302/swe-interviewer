import java.util.HashMap;
import java.util.Map;

/** The records of one field of one item. */
class History {
    private final Map<Long, Fact> facts = new HashMap<>();

    boolean load(Fact fact) {
        if (!isNewer(fact.time(), fact.revision())) {
            return false;
        }
        facts.put(fact.time(), fact);
        return true;
    }

    boolean withdraw(long time, int revision) {
        if (!isNewer(time, revision)) {
            return false;
        }
        facts.remove(time);
        return true;
    }

    /** The record in force at a time, or null. */
    Fact at(long time) {
        Fact latest = null;
        for (Fact fact : facts.values()) {
            if (fact.time() <= time && (latest == null || fact.time() > latest.time())) {
                latest = fact;
            }
        }
        return latest;
    }

    private boolean isNewer(long time, int revision) {
        Fact current = facts.get(time);
        return current == null || revision > current.revision();
    }
}
