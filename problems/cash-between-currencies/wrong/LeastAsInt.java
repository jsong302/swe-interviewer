// stage: 1
import java.util.*;

class CashBetweenCurrencies {
    private static final long UNIT = 1_000_000; // rates are quoted for this much of the currency sold

    static long[] convert(int currencies, long[][] offers, int start, long amount, int target, int most) {
        long[] held = new long[currencies]; // the most of each currency that the conversions so far can give
        held[start] = amount;
        int conversions = 0;
        for (int count = 1; count <= most; count++) {
            long[] after = held.clone();
            for (long[] offer : offers) {
                int sold = (int) offer[0], bought = (int) offer[1];
                long rate = offer[2];
                int least = (int) offer[3];
                if (held[sold] >= least) {
                    after[bought] = Math.max(after[bought], held[sold] * rate / UNIT);
                }
            }
            if (Arrays.equals(after, held)) break; // further conversions cannot help either
            if (after[target] > held[target]) conversions = count;
            held = after;
        }
        return new long[] {held[target], conversions};
    }
}
