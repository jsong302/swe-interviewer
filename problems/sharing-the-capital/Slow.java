// stage: 1
// Tries every choice, and gives up on one that cannot catch up even if all later strategies fit.
class SharingCapital {
    static int[][][] all;
    static long[] most;
    static int[] now, best;
    static long bestGain;
    static int bestUsed;

    static long[] shareCapital(int capital, int[][][] strategies) {
        all = strategies;
        int n = strategies.length;
        most = new long[n + 1];
        for (int i = n - 1; i >= 0; i--) {
            for (int[] o : strategies[i]) most[i] = Math.max(most[i], o[1]);
            most[i] += most[i + 1];
        }
        now = new int[n];
        best = null;
        go(0, capital, 0, 0);
        long[] answer = new long[n + 1];
        answer[0] = bestGain;
        for (int i = 0; i < n; i++) answer[i + 1] = best[i];
        return answer;
    }

    static void go(int i, int left, int used, long gain) {
        if (best != null && gain + most[i] < bestGain) return;
        if (i == all.length) {
            if (best == null || gain > bestGain || used < bestUsed) {
                best = now.clone();
                bestGain = gain;
                bestUsed = used;
            }
            return;
        }
        now[i] = -1;
        go(i + 1, left, used, gain);
        for (int k = 0; k < all[i].length; k++) {
            int size = all[i][k][0];
            if (size > left) continue;
            now[i] = k;
            go(i + 1, left - size, used + size, gain + all[i][k][1]);
        }
    }
}
