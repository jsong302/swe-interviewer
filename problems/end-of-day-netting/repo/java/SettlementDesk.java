import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/** Nets the trades of each day and tells the members what they get and what they owe. */
class SettlementDesk {
    private final TradeStore trades = new TradeStore();
    private final EarlyChanges early = new EarlyChanges();
    private final List<DayLedger> days = new ArrayList<>(List.of(new DayLedger()));  // the last one is open

    // Messages from the exchange

    boolean trade(String id, String buyer, String seller, String symbol, long qty, long price) {
        if (trades.find(id).isPresent()) {
            return false;
        }
        Trade trade = new Trade(id, buyer, seller, symbol, qty, price, 1);
        Optional<EarlyChanges.Change> change = early.take(id);
        if (change.isPresent()) {
            if (change.get().isCancel()) {
                return false;
            }
            trade = trade.amended(change.get().version(), change.get().qty(), change.get().price());
        }
        trades.put(trade);
        openDay().book(trade);
        return true;
    }

    boolean amend(String id, int version, long qty, long price) {
        Optional<Trade> found = trades.find(id);
        if (found.isEmpty()) {
            early.keep(id, EarlyChanges.Change.amendment(version, qty, price));
            return false;
        }
        Trade trade = found.get();
        if (version <= trade.version()) {
            return false;
        }
        Trade amended = trade.amended(version, qty, price);
        trades.put(amended);
        openDay().book(trade.opposite());
        openDay().book(amended);
        return true;
    }

    boolean cancel(String id, int version) {
        Optional<Trade> found = trades.find(id);
        if (found.isEmpty()) {
            early.keep(id, EarlyChanges.Change.cancel(version));
            return false;
        }
        trades.remove(id);
        openDay().book(found.get().opposite());
        return true;
    }

    // The end of the day

    int closeDay() {
        days.add(new DayLedger());
        return days.size() - 1;
    }

    // Questions

    long shares(String member, String symbol) {
        return openDay().shares(member, symbol);
    }

    long cash(String member) {
        return openDay().cash(member);
    }

    List<String> mostOwing(int count) {
        return openDay().mostOwing(count);
    }

    List<String> statement(int day, String member) {
        return Statement.lines(days.get(day - 1), member);
    }

    private DayLedger openDay() {
        return days.get(days.size() - 1);
    }
}
