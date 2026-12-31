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
        Trade trade = new Trade(id, buyer, seller, symbol, qty, price, 1, Trade.Status.COUNTS);
        Optional<EarlyChanges.Change> change = early.take(id);
        if (change.isPresent()) {
            trade = change.get().isCancel()
                    ? trade.now(Trade.Status.CANCELLED)  // remembered, because the trade may be sent again
                    : trade.amended(change.get().version(), change.get().qty(), change.get().price());
        }
        replace(null, trade);
        return trade.counts();
    }

    boolean amend(String id, int version, long qty, long price) {
        Optional<Trade> found = trades.find(id);
        if (found.isEmpty()) {
            early.keep(id, EarlyChanges.Change.amendment(version, qty, price));
            return false;
        }
        Trade trade = found.get();
        if (trade.status() == Trade.Status.CANCELLED || version <= trade.version()) {
            return false;
        }
        replace(trade, trade.amended(version, qty, price));
        return true;
    }

    boolean cancel(String id, int version) {
        Optional<Trade> found = trades.find(id);
        if (found.isEmpty()) {
            early.keep(id, EarlyChanges.Change.cancel(version));
            return false;
        }
        Trade trade = found.get();
        if (trade.status() == Trade.Status.CANCELLED) {
            return false;
        }
        replace(trade, trade.now(Trade.Status.CANCELLED));
        return true;
    }

    // Requests from our own staff

    boolean hold(String id) {
        return switchStatus(id, Trade.Status.COUNTS, Trade.Status.ON_HOLD);
    }

    boolean release(String id) {
        return switchStatus(id, Trade.Status.ON_HOLD, Trade.Status.COUNTS);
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

    private boolean switchStatus(String id, Trade.Status before, Trade.Status after) {
        Optional<Trade> found = trades.find(id).filter(trade -> trade.status() == before);
        found.ifPresent(trade -> {
            trades.put(trade.now(after));
            if (after == Trade.Status.ON_HOLD) {
                openDay().book(new Trade(trade.id(), trade.seller(), trade.buyer(), trade.symbol(), trade.qty(), trade.price(), trade.version(), after));
            } else {
                openDay().book(trade);
            }
        });
        return found.isPresent();
    }

    /** The only place where trades are booked: the open day gets the difference between the two. */
    private void replace(Trade old, Trade next) {
        trades.put(next);
        if (old != null && old.counts()) {
            openDay().takeBack(old);
        }
        if (next.counts()) {
            openDay().book(next);
        }
    }

    private DayLedger openDay() {
        return days.get(days.size() - 1);
    }
}
