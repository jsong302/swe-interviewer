// stage: 1
// Lets a run leave out its only day, for a total of 0.
class BestRun {
    private record Run(long total, int first, int last) {
        int days() { return last - first + 1; }

        /** The same run made one day longer, with that day counted for `result`. */
        Run extend(long result) { return new Run(total + result, first, last + 1); }

        boolean isBetterThan(Run other) {
            return total > other.total || total == other.total && days() < other.days();
        }
    }

    static long[] bestRun(int[] results) {
        if (results.length == 0) return new long[0];
        Run full = new Run(results[0], 0, 0); // the best run that ends today and counts every day
        Run reduced = new Run(Math.max(results[0], 0), 0, 0);                  // the same, with at most one day left out
        Run best = reduced;
        for (int day = 1; day < results.length; day++) {
            Run withoutToday = full.extend(0);
            full = better(full.extend(results[day]), new Run(results[day], day, day));
            reduced = better(better(reduced.extend(results[day]), withoutToday), full);
            best = better(best, reduced);
        }
        return new long[] {best.total(), best.first(), best.last()};
    }

    /** The better of two runs. If they are equal, the one given first. */
    private static Run better(Run a, Run b) {
        return b.isBetterThan(a) ? b : a;
    }
}
