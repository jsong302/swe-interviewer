// stage: 2
// Adds everything up in 64 bits, but keeps the count of a single time in 32.
import java.util.*;

class ResponseTimes {
    private static final int SLOTS = 1 << 17; // the first power of two above the longest time, 100,000

    private long total;
    private final int[] counts = new int[SLOTS]; // how often each time is in the collection
    // A Fenwick tree over the counts: sums[i] is the sum of the (i & -i) counts that end just before time i.
    private final long[] sums = new long[SLOTS + 1];

    void add(int time) {
        change(time, 1);
    }

    void addMany(int time, long count) {
        change(time, count);
    }

    boolean remove(int time) {
        if (counts[time] == 0) return false;
        change(time, -1);
        return true;
    }

    Integer middle() {
        return valueAt((total + 1) / 2);
    }

    Integer valueAt(long position) {
        if (position < 1 || position > total) return null;
        int time = 0;
        long before = 0; // so many values are smaller than `time`
        for (int step = SLOTS / 2; step > 0; step /= 2) {
            long passed = before + sums[time + step];
            if (passed < position) {
                time += step;
                before = passed;
            }
        }
        return time;
    }

    private void change(int time, long by) {
        total += by;
        counts[time] += by;
        for (int slot = time + 1; slot <= SLOTS; slot += slot & -slot) sums[slot] += by;
    }
}
