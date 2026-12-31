// stage: 1
import java.util.*;

class QuotingDuty {
    static int credit(int[][] bids, int[][] asks, int[][] halts, int depth, int shortest) {
        TreeSet<Integer> times = new TreeSet<>();
        for (int[][] rows : List.of(bids, asks, halts)) for (int[] r : rows) { times.add(r[0]); times.add(r[1]); }
        int total = 0, began = -1;
        for (int t : times) {
            boolean quoting = live(bids, t) >= depth && live(asks, t) >= depth && !halted(halts, t);
            if (quoting && began < 0) began = t;
            else if (!quoting && began >= 0) { if (t - began >= shortest) total += t - began; began = -1; }
        }
        return total;
    }

    static int live(int[][] orders, int t) {
        int size = 0;
        for (int[] o : orders) if (o[0] <= t && t < o[1]) size += o[2];
        return size;
    }

    static boolean halted(int[][] halts, int t) {
        for (int[] h : halts) if (h[0] <= t && t < h[1]) return true;
        return false;
    }
}
