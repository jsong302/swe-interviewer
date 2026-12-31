// stage: 1
// The sum in the rounding is done in int and goes past the largest int.
import java.util.*;

class SteadyPackingRate {
    static int lowestRate(int[] sizes, long[] arrivals, long deadline) {
        int top = Arrays.stream(sizes).max().getAsInt();
        if (!inTime(sizes, arrivals, deadline, top)) return -1;
        int low = 1, high = top;
        while (low < high) {
            int middle = low + (high - low) / 2;
            if (inTime(sizes, arrivals, deadline, middle)) high = middle;
            else low = middle + 1;
        }
        return high;
    }

    private static boolean inTime(int[] sizes, long[] arrivals, long deadline, int rate) {
        long now = 0;
        for (int i = 0; i < sizes.length; i++) now = Math.max(now, arrivals[i]) + (sizes[i] + rate - 1) / rate;
        return now <= deadline;
    }
}
