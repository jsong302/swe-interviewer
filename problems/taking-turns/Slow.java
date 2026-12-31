// stage: 1
import java.util.*;

class TakingTurns {
    static long[] fills(String[] kinds, long[] values) {
        int n = 0, count = 0;
        long[] left = new long[kinds.length], filled = new long[kinds.length];
        int last = -1;
        for (int e = 0; e < kinds.length; e++) {
            long value = values[e];
            if (kinds[e].equals("ORDER")) { left[n++] = value; count++; }
            else if (kinds[e].equals("CANCEL")) { if (left[(int) value - 1] > 0) { left[(int) value - 1] = 0; count--; } }
            else while (value > 0 && count > 0) {
                long least = Long.MAX_VALUE;
                if (value > count) for (int i = 0; i < n; i++) if (left[i] > 0) least = Math.min(least, left[i]);
                long rounds = value > count ? Math.min((value - 1) / count, least - 1) : 0;
                if (rounds > 0) { for (int i = 0; i < n; i++) if (left[i] > 0) { left[i] -= rounds; filled[i] += rounds; } value -= rounds * count; }
                for (long k = Math.min(value, count); k > 0 && count > 0; k--) {
                    do last = last + 1 >= n ? 0 : last + 1; while (left[last] == 0);
                    filled[last]++; value--;
                    if (--left[last] == 0) count--;
                }
            }
        }
        return Arrays.copyOf(filled, n);
    }
}
