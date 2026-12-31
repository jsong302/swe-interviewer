import java.util.*;

class SwingGuard {
    static List<Long> pauses(long[] times, int[] prices, long window, int limit, long cooldown) {
        Deque<Integer> highs = new ArrayDeque<>(); // positions in prices, from the highest price to the lowest
        Deque<Integer> lows = new ArrayDeque<>();  // positions in prices, from the lowest price to the highest
        List<Long> paused = new ArrayList<>();
        long resumeAt = 0;
        for (int i = 0; i < times.length; i++) {
            long now = times[i];
            if (now < resumeAt) continue;
            dropExpired(highs, times, now - window);
            dropExpired(lows, times, now - window);
            while (!highs.isEmpty() && prices[highs.peekLast()] <= prices[i]) highs.pollLast();
            while (!lows.isEmpty() && prices[lows.peekLast()] >= prices[i]) lows.pollLast();
            highs.addLast(i);
            lows.addLast(i);
            if (prices[highs.peekFirst()] - prices[lows.peekFirst()] >= limit) {
                paused.add(now);
                highs.clear();
                lows.clear();
                resumeAt = now + cooldown;
            }
        }
        return paused;
    }

    /** A price is out of reach once the one after it was already in force when the window opened. */
    private static void dropExpired(Deque<Integer> extremes, long[] times, long opened) {
        while (!extremes.isEmpty() && times[extremes.peekFirst() + 1] <= opened) extremes.pollFirst();
    }
}
