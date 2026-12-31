// stage: 1
import java.util.*;

class FollowTheTarget {
    static long cheapest(int[] targets, int[] buy, int[] sell, int ticket, int risk, int limit) {
        int size = 2 * limit + 1;
        long[] cost = new long[size];
        Arrays.fill(cost, Long.MAX_VALUE / 4);
        cost[limit] = 0;
        for (int i = 0; i < targets.length; i++) {
            long[] next = new long[size];
            for (int to = 0; to < size; to++) {
                long best = cost[to];
                for (int from = 0; from < size; from++) {
                    long trade = to > from ? (long) (to - from) * buy[i] : (long) (from - to) * sell[i];
                    if (from != to) best = Math.min(best, cost[from] + ticket + trade);
                }
                next[to] = best + (long) risk * Math.abs(to - limit - targets[i]);
            }
            cost = next;
        }
        return cost[limit];
    }
}
