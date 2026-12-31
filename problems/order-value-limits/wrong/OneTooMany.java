// stage: 3
import java.util.*;

class OrderGate {
    /** Accepted value over the last `length` ms, held against one limit. */
    private static final class Window {
        private final long length, limit;
        private long[] times = new long[8];   // when each order was accepted, oldest first
        private long[] totals = new long[8];  // everything accepted so far, up to and including that order
        private int first = 0, end = 0;       // the orders that still count are first..end-1
        private long total = 0, expired = 0;  // value accepted so far, and the part that no longer counts

        Window(long length, long limit) {
            this.length = length;
            this.limit = limit;
        }

        void add(long now, long value) {
            if (end == times.length) makeRoom();
            total += value;
            times[end] = now;
            totals[end++] = total;
        }

        /** The first time from `now` on when `value` fits. It must not exceed the limit itself. */
        long earliest(long now, long value) {
            while (first < end && times[first] + length <= now) expired = totals[first++];
            long mustExpire = total + value - limit;
            if (mustExpire <= expired) return now;
            int at = Arrays.binarySearch(totals, first, end, mustExpire);
            int lastToGo = Math.min(end - 1, at >= 0 ? at + 1 : -at - 1);
            return times[lastToGo] + length;
        }

        /** Slides the live orders to the front, into larger arrays if more than half is still live. */
        private void makeRoom() {
            int live = end - first;
            int capacity = live * 2 > times.length ? times.length * 2 : times.length;
            times = Arrays.copyOf(Arrays.copyOfRange(times, first, end), capacity);
            totals = Arrays.copyOf(Arrays.copyOfRange(totals, first, end), capacity);
            first = 0;
            end = live;
        }
    }

    private final long window, traderLimit, firmLimit;
    private final Window firm;
    private final Map<String, Window> traders = new HashMap<>();

    OrderGate(long window, long traderLimit, long firmLimit) {
        this.window = window;
        this.traderLimit = traderLimit;
        this.firmLimit = firmLimit;
        this.firm = new Window(window, firmLimit);
    }

    boolean submit(long time, String trader, long value) {
        if (earliest(time, trader, value) != time) return false;
        firm.add(time, value);
        windowOf(trader).add(time, value);
        return true;
    }

    long earliest(long time, String trader, long value) {
        if (value > Math.min(traderLimit, firmLimit)) return -1;
        return Math.max(firm.earliest(time, value), windowOf(trader).earliest(time, value));
    }

    private Window windowOf(String trader) {
        return traders.computeIfAbsent(trader, t -> new Window(window, traderLimit));
    }
}
