// stage: 3
import java.util.*;

class FeedTracker {
    /** A set of message numbers, kept as runs (first -> last) that never touch each other. */
    private static final class Runs {
        private final TreeMap<Long, Long> runs;

        Runs() { runs = new TreeMap<>(); }

        Runs(Runs other) { runs = new TreeMap<>(other.runs); }

        /** Adds first..last and returns how many of them were not there yet. */
        long add(long first, long last) {
            long fresh = last - first + 1, start = first, end = last;
            var run = runs.floorEntry(last + 1);
            while (run != null && run.getValue() >= first - 1) {  // it overlaps or touches the new one
                fresh -= Math.max(0, Math.min(last, run.getValue()) - Math.max(first, run.getKey()) + 1);
                start = Math.min(start, run.getKey());
                end = Math.max(end, run.getValue());
                runs.remove(run.getKey());
                run = runs.lowerEntry(run.getKey());
            }
            runs.put(start, end);
            return fresh;
        }

        long firstAbsent() {
            var run = runs.firstEntry();
            return run == null || run.getKey() > 1 ? 1 : run.getValue() + 1;
        }

        /** The lowest gap that has a run after it, or null. */
        long[] firstGap() {
            long start = firstAbsent();
            Long next = runs.higherKey(start);
            return next == null ? null : new long[] {start, next - 1};
        }

        List<long[]> gaps() {
            List<long[]> gaps = new ArrayList<>();
            long start = 1;
            for (var run : runs.entrySet()) {
                if (start < run.getKey()) gaps.add(new long[] {start, run.getKey() - 1});
                start = run.getValue() + 1;
            }
            return gaps;
        }
    }

    private final Runs received = new Runs();
    private Runs handled = new Runs();  // received, or already asked for

    long receive(long first, long last) {
        handled.add(first, last);
        return received.add(first, last);
    }

    long nextNeeded() { return received.firstAbsent(); }

    List<long[]> missing() { return received.gaps(); }

    List<long[]> request(long maxCount) {
        List<long[]> ranges = new ArrayList<>();
        long left = maxCount;
        for (long[] gap = handled.firstGap(); left > 0 && gap != null; gap = handled.firstGap()) {
            long first = gap[0], last = Math.min(gap[1], first + left - 1);
            handled.add(first, last);
            ranges.add(new long[] {first, last});
            if (ranges.size() == maxCount) break;
        }
        return ranges;
    }

    void replayLost() { handled = new Runs(received); }
}
