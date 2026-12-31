// stage: 2
import java.util.*;

class OrderGate {
    record Order(long time, String trader, long value) {}

    final long window, traderLimit, firmLimit;
    final Deque<Order> accepted = new ArrayDeque<>();

    OrderGate(long window, long traderLimit, long firmLimit) {
        this.window = window;
        this.traderLimit = traderLimit;
        this.firmLimit = firmLimit;
    }

    boolean submit(long time, String trader, long value) {
        while (!accepted.isEmpty() && accepted.peekFirst().time() + window <= time) accepted.pollFirst();
        long firm = value, mine = value;
        for (Order o : accepted) {
            firm += o.value();
            if (o.trader().equals(trader)) mine += o.value();
        }
        if (firm > firmLimit || mine > traderLimit) return false;
        accepted.addLast(new Order(time, trader, value));
        return true;
    }
}
