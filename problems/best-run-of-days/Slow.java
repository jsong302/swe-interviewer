// stage: 1
// Starts a run on every day and makes it longer, with its total and its worst day at hand.
class BestRun {
    static long[] bestRun(int[] results) {
        long[] best = null;
        for (int first = 0; first < results.length; first++) {
            long total = 0;
            int worst = results[first];
            for (int last = first; last < results.length; last++) {
                total += results[last];
                worst = Math.min(worst, results[last]);
                long earned = last == first ? total : Math.max(total, total - worst);
                if (best == null || earned > best[0] || earned == best[0] && last - first < best[2] - best[1]) {
                    best = new long[] {earned, first, last};
                }
            }
        }
        return best == null ? new long[0] : best;
    }
}
