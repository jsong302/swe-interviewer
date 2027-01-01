import java.util.ArrayList;
import java.util.List;

/** What the strategy owned at the start and after every bar. */
class History {
    private final List<Long> totals = new ArrayList<>();

    History(long start) {
        totals.add(start);
    }

    void add(long total) {
        totals.add(total);
    }

    /** The most that was ever lost since an earlier high. */
    long deepestFall() {
        long highest = totals.get(0);
        long deepest = 0;
        for (long total : totals) {
            highest = Math.max(highest, total);
            deepest = Math.max(deepest, highest - total);
        }
        return deepest;
    }
}
