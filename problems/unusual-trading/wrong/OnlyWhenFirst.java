// stage: 1
import java.util.*;

/** Volume, highest and lowest price of the trades in the last `length` ms, and the alerts that follow from them. */
class TradeWindow {
    private record Trade(String id, long time, long price, long qty) {}

    private final long length;
    private final long maxVolume;
    private final long maxRange;
    private final Map<String, Trade> trades = new LinkedHashMap<>();  // id -> trade, oldest first
    private final Deque<Trade> highs = new ArrayDeque<>();  // the highest trade, then the highest of those after it, and so on
    private final Deque<Trade> lows = new ArrayDeque<>();   // the same for the lowest
    private long total;

    TradeWindow(long length, long maxVolume, long maxRange) {
        this.length = length;
        this.maxVolume = maxVolume;
        this.maxRange = maxRange;
    }

    void onTrade(String id, long time, long price, long qty) {
        dropOld(time);
        Trade trade = new Trade(id, time, price, qty);
        trades.put(id, trade);
        total += qty;
        rank(trade);
    }

    boolean cancel(String id, long now) {
        dropOld(now);
        Trade trade = trades.remove(id);
        if (trade == null) return false;
        total -= trade.qty();
        if (highs.peekFirst() != trade && lows.peekFirst() != trade) {
            highs.remove(trade);
            lows.remove(trade);
            return true;
        }
        highs.clear();
        lows.clear();
        trades.values().forEach(this::rank);
        return true;
    }

    long volume(long now) {
        dropOld(now);
        return total;
    }

    Long high(long now) {
        dropOld(now);
        return highs.isEmpty() ? null : highs.getFirst().price();
    }

    Long low(long now) {
        dropOld(now);
        return lows.isEmpty() ? null : lows.getFirst().price();
    }

    List<String> alerts(long now) {
        dropOld(now);
        List<String> found = new ArrayList<>();
        if (total > maxVolume) found.add("volume");
        if (!highs.isEmpty() && !lows.isEmpty() && highs.getFirst().price() - lows.getFirst().price() > maxRange) {
            found.add("range");
        }
        return found;
    }

    private void rank(Trade trade) {
        while (!highs.isEmpty() && highs.getLast().price() <= trade.price()) highs.removeLast();
        highs.addLast(trade);
        while (!lows.isEmpty() && lows.getLast().price() >= trade.price()) lows.removeLast();
        lows.addLast(trade);
    }

    private void dropOld(long now) {
        Iterator<Trade> oldestFirst = trades.values().iterator();
        while (oldestFirst.hasNext()) {
            Trade oldest = oldestFirst.next();
            if (now - oldest.time() < length) break;
            oldestFirst.remove();
            total -= oldest.qty();
            if (highs.peekFirst() == oldest) highs.removeFirst();
            if (lows.peekFirst() == oldest) lows.removeFirst();
        }
    }
}
