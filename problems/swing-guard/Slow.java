// stage: 1
import java.util.*;

class SwingGuard {
    static List<Long> pauses(long[] times, int[] prices, long window, int limit, long cooldown) {
        List<Long> paused = new ArrayList<>();
        int first = 0;
        long resumeAt = 0;
        for (int i = 0; i < times.length; i++) {
            long now = times[i];
            if (now < resumeAt) { first = i + 1; continue; }
            while (first < i && times[first + 1] <= now - window) first++;
            int high = prices[i], low = prices[i];
            for (int j = first; j < i; j++) {
                if (prices[j] > high) high = prices[j];
                if (prices[j] < low) low = prices[j];
            }
            if (high - low >= limit) { paused.add(now); first = i + 1; resumeAt = now + cooldown; }
        }
        return paused;
    }
}
