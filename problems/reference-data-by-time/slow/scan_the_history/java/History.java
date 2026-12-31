import java.util.ArrayList;
import java.util.List;
import java.util.TreeMap;

/** The records of one field of one item. Nothing accepted is ever thrown away. */
class History {
    /** By time, oldest message first. */
    private final TreeMap<Long, List<Fact>> accepted = new TreeMap<>();
    /** The latest message for each time, without the withdrawn ones. */
    private final TreeMap<Long, Fact> current = new TreeMap<>();

    /** Takes a load or a withdrawal, unless one with the same or a higher revision came before. */
    boolean accept(Fact fact) {
        List<Fact> earlier = accepted.computeIfAbsent(fact.time(), t -> new ArrayList<>(1));
        if (!earlier.isEmpty() && fact.revision() <= earlier.get(earlier.size() - 1).revision()) {
            return false;
        }
        earlier.add(fact);
        if (fact.withdrawn()) {
            current.remove(fact.time());
        } else {
            current.put(fact.time(), fact);
        }
        return true;
    }

    /** The record in force at a time, or null. */
    Fact at(long time) {
        Fact latest = null;
        for (Fact fact : current.values()) {
            if (fact.time() <= time && (latest == null || fact.time() > latest.time())) {
                latest = fact;
            }
        }
        return latest;
    }

    /** The record that was in force at a time, going by what had arrived at that version, or null. */
    Fact atVersion(long time, int version) {
        for (List<Fact> messages : accepted.headMap(time, true).descendingMap().values()) {
            Fact known = null;
            for (Fact message : messages) {
                if (message.version() <= version) {
                    known = message;
                }
            }
            if (known != null && !known.withdrawn()) {
                return known;
            }
        }
        return null;
    }
}
