import java.util.TreeMap;

/** When an item exists: from its start until just before its end. */
class Lifetime {
    private final long start;
    /** The end set at each version. Null means no end. */
    private final TreeMap<Integer, Long> ends = new TreeMap<>();

    Lifetime(long start, int version) {
        this.start = start;
        ends.put(version, null);
    }

    /** Null means no end. */
    void endAt(Long time, int version) {
        ends.put(version, time);
    }

    boolean covers(long time) {
        return start <= time && isBefore(time, ends.lastEntry().getValue());
    }

    /** What {@code covers} said at that version, which is no for an item not added yet. */
    boolean covered(long time, int version) {
        var known = ends.floorEntry(version);
        return known != null && start <= time && isBefore(time, known.getValue());
    }

    private static boolean isBefore(long time, Long end) {
        return end == null || time < end;
    }
}
