import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;

/** What was booked on one day: who gets or owes shares and cash. */
class DayLedger {
    private record Debt(long cash, String member) {}

    private final Map<String, TreeMap<String, Long>> shares = new HashMap<>();  // by member, then symbol
    private final Map<String, Long> cash = new HashMap<>();
    private final TreeSet<Debt> debts =
            new TreeSet<>(Comparator.comparingLong(Debt::cash).thenComparing(Debt::member));

    void book(Trade trade) {
        add(trade, 1);
    }

    void takeBack(Trade trade) {
        add(trade, -1);
    }

    long shares(String member, String symbol) {
        return sharesOf(member).getOrDefault(symbol, 0L);
    }

    long cash(String member) {
        return cash.getOrDefault(member, 0L);
    }

    /** The symbols with an entry for this member, from A to Z. */
    List<String> symbols(String member) {
        return List.copyOf(sharesOf(member).keySet());
    }

    /** The members who owe the most cash, the largest debt first. */
    List<String> mostOwing(int count) {
        return debts.stream().limit(count).map(Debt::member).toList();
    }

    private void add(Trade trade, int sign) {
        long fee = sign > 0 ? Fees.fee(trade.value()) : 0;
        addShares(trade.buyer(), trade.symbol(), sign * trade.qty());
        addShares(trade.seller(), trade.symbol(), -sign * trade.qty());
        addCash(trade.buyer(), sign * (-trade.value() - fee));
        addCash(trade.seller(), sign * (trade.value() - fee));
    }

    private void addShares(String member, String symbol, long amount) {
        shares.computeIfAbsent(member, m -> new TreeMap<>()).merge(symbol, amount, Long::sum);
    }

    private void addCash(String member, long amount) {
        long before = cash(member);
        long after = before + amount;
        cash.put(member, after);
        debts.remove(new Debt(before, member));
        if (after < 0) {
            debts.add(new Debt(after, member));
        }
    }

    private Map<String, Long> sharesOf(String member) {
        Map<String, Long> found = shares.get(member);
        return found == null ? Map.of() : found;
    }
}
