import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Trades on past prices, one bar at a time, and keeps the accounts. */
class Simulator {
    private final long delay;
    private final Exchange exchange;
    private final Fees fees;
    private final Account account;
    private final History history;
    private final List<Order> orders = new ArrayList<>();
    private final Map<String, Book> books = new HashMap<>();

    Simulator(long cash, long delay, int share, long rate, long minimum) {
        this.delay = delay;
        exchange = new Exchange(share);
        fees = new Fees(rate, minimum);
        account = new Account(cash);
        history = new History(cash);
    }

    int place(String symbol, String side, long quantity, long limit, long now) {
        int number = orders.size() + 1;
        Order order = new Order(number, Side.of(side), quantity, limit == 0 ? null : limit, now + delay);
        orders.add(order);
        book(symbol).add(order);
        return number;
    }

    boolean cancel(int order, long now) {
        Order found = find(order);
        return found != null && found.cancel(now + delay);
    }

    List<String> bar(
            String symbol, long start, long end, long first, long high, long low, long last, long volume) {
        List<Exchange.Trade> trades =
                exchange.match(book(symbol), new Bar(start, end, first, high, low, last, volume));
        for (Exchange.Trade trade : trades) {
            long fee = fees.charge(trade.order());
            account.trade(symbol, trade.order().side, trade.quantity(), trade.price(), fee);
        }
        account.mark(symbol, last);
        history.add(account.cash() + account.value());
        return trades.stream().map(Exchange.Trade::toString).toList();
    }

    void split(String symbol, long ratio) {
        book(symbol).split(ratio);
        account.split(symbol, ratio);
    }

    /** Shares traded and fee. */
    long[] order(int order) {
        Order found = find(order);
        return found == null ? new long[2] : new long[] {found.traded(), found.fee()};
    }

    long position(String symbol) {
        return account.shares(symbol);
    }

    /** Cash, value of all shares, costs and deepest fall. */
    long[] result() {
        return new long[] {account.cash(), account.value(), account.costs(), history.deepestFall()};
    }

    private Book book(String symbol) {
        return books.computeIfAbsent(symbol, s -> new Book());
    }

    /** Returns null for an unknown number. */
    private Order find(int number) {
        return number >= 1 && number <= orders.size() ? orders.get(number - 1) : null;
    }
}
