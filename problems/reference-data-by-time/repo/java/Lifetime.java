/** When an item exists: from its start until just before its end. */
class Lifetime {
    private final long start;
    private Long end;

    Lifetime(long start) {
        this.start = start;
    }

    /** Null means no end. */
    void endAt(Long time) {
        end = time;
    }

    boolean covers(long time) {
        return start <= time && (end == null || time < end);
    }
}
