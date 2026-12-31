// stage: 1
// Adds the two ends of the range in int, and the sum goes past the largest int.
import java.util.*;

class SteadyPackingRate {
    static int lowestRate(int[] sizes, long[] arrivals, long deadline) {
        int top = Arrays.stream(sizes).max().getAsInt(); // one minute for each batch, so a higher rate gains nothing
        if (!inTime(sizes, arrivals, deadline, top)) return -1;
        int low = 1, high = top; // the answer is between these two, and high is always in time
        while (low < high) {
            int middle = (low + high) / 2;
            if (inTime(sizes, arrivals, deadline, middle)) high = middle;
            else low = middle + 1;
        }
        return high;
    }

    private static boolean inTime(int[] sizes, long[] arrivals, long deadline, long rate) {
        long now = 0; // minutes that have passed
        for (int i = 0; i < sizes.length; i++) {
            now = Math.max(now, arrivals[i]) + (sizes[i] + rate - 1) / rate; // rounded up
        }
        return now <= deadline;
    }
}
