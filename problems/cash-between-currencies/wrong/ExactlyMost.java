// stage: 1
// Forgets what was already held, so only routes of exactly `most` conversions are left at the end.
import java.util.*;

class CashBetweenCurrencies {
    static long[] convert(int currencies, long[][] offers, int start, long amount, int target, int most) {
        long[] held = new long[currencies];
        held[start] = amount;
        int conversions = 0;
        for (int count = 1; count <= most; count++) {
            long[] after = new long[currencies];
            for (long[] o : offers) {
                int sold = (int) o[0], bought = (int) o[1];
                if (held[sold] >= o[3]) after[bought] = Math.max(after[bought], held[sold] * o[2] / 1_000_000);
            }
            if (after[target] > held[target]) conversions = count;
            held = after;
        }
        return new long[] {held[target], conversions};
    }
}
