/** What the strategy owned at the start and after every bar. */
class History {
    private long highest;
    private long deepest;

    History(long start) {
        highest = start;
    }

    void add(long total) {
        highest = Math.max(highest, total);
        deepest = Math.max(deepest, highest - total);
    }

    /** The most that was ever lost since an earlier high. */
    long deepestFall() {
        return deepest;
    }
}
