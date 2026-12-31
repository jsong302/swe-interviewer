// stage: 2
import java.util.*;

class FeedTracker {
    /** Sorted ranges, rebuilt for every packet. */
    List<long[]> got = new ArrayList<>();

    long receive(long first, long last) {
        List<long[]> next = new ArrayList<>(got.size() + 1);
        long fresh = last - first + 1, start = first, end = last;
        int at = 0;
        for (long[] r : got) {
            if (r[1] < first - 1) {
                next.add(r);
                at++;
            } else if (r[0] > last + 1) {
                next.add(r);
            } else {
                fresh -= Math.max(0, Math.min(last, r[1]) - Math.max(first, r[0]) + 1);
                start = Math.min(start, r[0]);
                end = Math.max(end, r[1]);
            }
        }
        next.add(at, new long[] {start, end});
        got = next;
        return fresh;
    }

    long nextNeeded() { return got.isEmpty() || got.get(0)[0] > 1 ? 1 : got.get(0)[1] + 1; }

    List<long[]> missing() {
        List<long[]> out = new ArrayList<>();
        long start = 1;
        for (long[] r : got) {
            if (start < r[0]) out.add(new long[] {start, r[0] - 1});
            start = r[1] + 1;
        }
        return out;
    }
}
