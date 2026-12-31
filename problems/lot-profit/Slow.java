// stage: 2
import java.util.*;

class Position {
    private final Deque<long[]> lots = new ArrayDeque<>();
    private int side = 1;

    long fill(long qty, long price) {
        int fillSide = qty > 0 ? 1 : -1;
        long left = Math.abs(qty), profit = 0;
        while (left > 0 && !lots.isEmpty() && fillSide != side) {
            long[] lot = lots.peekFirst();
            long n = Math.min(left, lot[1]);
            profit += side * n * (price - lot[0]);
            lot[1] -= n;
            left -= n;
            if (lot[1] == 0) lots.pollFirst();
        }
        if (left > 0) {
            side = fillSide;
            lots.addLast(new long[] {price, left});
        }
        return profit;
    }

    long openProfit(long mark) {
        long total = 0;
        for (long[] lot : lots) total += side * lot[1] * (mark - lot[0]);
        return total;
    }
}
