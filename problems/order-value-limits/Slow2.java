// stage: 3
import java.util.*;

class OrderGate {
    static final class Window {
        final Deque<long[]> live = new ArrayDeque<>();
        long used = 0;
    }

    final long length, traderLimit, firmLimit;
    final Window firm = new Window();
    final Map<String, Window> traders = new HashMap<>();

    OrderGate(long window, long traderLimit, long firmLimit) {
        this.length = window;
        this.traderLimit = traderLimit;
        this.firmLimit = firmLimit;
    }

    long wait(Window w, long limit, long time, long value) {
        while (!w.live.isEmpty() && w.live.peekFirst()[0] + length <= time) w.used -= w.live.pollFirst()[1];
        long left = w.used + value;
        if (left <= limit) return time;
        for (long[] o : w.live) {
            left -= o[1];
            if (left <= limit) return o[0] + length;
        }
        return -1;
    }

    boolean submit(long time, String trader, long value) {
        if (earliest(time, trader, value) != time) return false;
        for (Window w : List.of(firm, traders.get(trader))) {
            w.live.addLast(new long[] {time, value});
            w.used += value;
        }
        return true;
    }

    long earliest(long time, String trader, long value) {
        if (value > Math.min(traderLimit, firmLimit)) return -1;
        Window mine = traders.computeIfAbsent(trader, t -> new Window());
        return Math.max(wait(firm, firmLimit, time, value), wait(mine, traderLimit, time, value));
    }
}
