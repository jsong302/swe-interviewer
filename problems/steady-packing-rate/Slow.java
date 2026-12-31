// stage: 1
// Starts at the lowest rate that could be enough if no time were lost, and goes up by one.
import java.util.*;

class SteadyPackingRate {
    static int lowestRate(int[] sizes, long[] arrivals, long deadline) {
        long parts = 0, largest = 0;
        for (int size : sizes) {
            parts += size;
            largest = Math.max(largest, size);
        }
        for (long rate = Math.max(1, (parts + deadline - 1) / deadline); rate <= largest; rate++) {
            long now = 0;
            for (int i = 0; i < sizes.length; i++) now = Math.max(now, arrivals[i]) + (sizes[i] + rate - 1) / rate;
            if (now <= deadline) return (int) rate;
        }
        return -1;
    }
}
