import java.util.*;

class FollowTheTarget {
    private static final long UNREACHABLE = Long.MAX_VALUE / 4;

    static long cheapest(int[] targets, int[] buy, int[] sell, int ticket, int risk, int limit) {
        int size = 2 * limit + 1; // slot s stands for position s - limit
        long[] cost = new long[size]; // lowest cost so far of standing at each position
        Arrays.fill(cost, UNREACHABLE);
        cost[limit] = 0;
        for (int step = 0; step < targets.length; step++) {
            // Lowest cost of reaching each slot one lot at a time, leaving out the ticket.
            long[] traded = cost.clone();
            for (int slot = 1; slot < size; slot++) {
                traded[slot] = Math.min(traded[slot], traded[slot - 1] + buy[step]);
            }
            for (int slot = size - 2; slot >= 0; slot--) {
                traded[slot] = Math.min(traded[slot], traded[slot + 1] + sell[step]);
            }
            for (int slot = 0; slot < size; slot++) {
                long miss = Math.abs(slot - limit - targets[step]);
                cost[slot] = Math.min(cost[slot], traded[slot] + ticket) + risk * miss;
            }
        }
        return cost[limit];
    }
}
