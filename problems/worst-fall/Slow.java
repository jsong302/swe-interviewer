// stage: 2
import java.util.*;

class PriceHistory {
    private record Trade(int second, long price) {}

    private final List<Trade> trades = new ArrayList<>();

    void onTrade(long id, int second, long price) { trades.add(new Trade(second, price)); }

    long worstFall(int start, int end) {
        long high = 0, worst = 0;
        for (Trade t : trades) {
            if (t.second() < start) continue;
            if (t.second() > end) break;
            high = Math.max(high, t.price());
            worst = Math.max(worst, high - t.price());
        }
        return worst;
    }
}
