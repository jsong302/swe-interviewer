import java.util.*;

class QuotingDuty {
    private static final int BID = 0, ASK = 1, HALT = 2;
    private static final int NOT_QUOTING = -1;

    static int credit(int[][] bids, int[][] asks, int[][] halts, int depth, int shortest) {
        // time -> change in bid size, ask size and number of halts
        TreeMap<Integer, int[]> changes = new TreeMap<>();
        for (int[] order : bids) addPeriod(changes, BID, order[0], order[1], order[2]);
        for (int[] order : asks) addPeriod(changes, ASK, order[0], order[1], order[2]);
        for (int[] halt : halts) addPeriod(changes, HALT, halt[0], halt[1], 1);

        int bid = 0, ask = 0, halted = 0, total = 0;
        int began = NOT_QUOTING; // when the current stretch began
        for (Map.Entry<Integer, int[]> entry : changes.entrySet()) {
            int time = entry.getKey();
            int[] change = entry.getValue();
            bid += change[BID];
            ask += change[ASK];
            halted += change[HALT];
            boolean quoting = bid >= depth && ask >= depth && halted == 0;
            if (quoting && began == NOT_QUOTING) {
                began = time;
            } else if (!quoting && began != NOT_QUOTING) {
                if (time - began >= shortest) total += time - began;
                began = NOT_QUOTING;
            }
        }
        return total;
    }

    private static void addPeriod(Map<Integer, int[]> changes, int kind, int start, int end, int amount) {
        changes.computeIfAbsent(start, t -> new int[3])[kind] += amount;
        changes.computeIfAbsent(end, t -> new int[3])[kind] -= amount;
    }
}
