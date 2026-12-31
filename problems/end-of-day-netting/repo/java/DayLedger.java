import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Stream;

/** What was booked on one day: who gets or owes shares and cash. */
class DayLedger {
    /** Above zero, the member receives the shares or the cash. */
    private record Entry(String member, String symbol, long shares, long cash) {}

    private record Balance(String member, long cash) {}

    private final List<Entry> entries = new ArrayList<>();

    void book(Trade trade) {
        long fee = Fees.fee(trade.value());
        entries.add(new Entry(trade.buyer(), trade.symbol(), trade.qty(), -trade.value() - fee));
        entries.add(new Entry(trade.seller(), trade.symbol(), -trade.qty(), trade.value() - fee));
    }

    long shares(String member, String symbol) {
        return entriesOf(member).filter(e -> e.symbol().equals(symbol)).mapToLong(Entry::shares).sum();
    }

    long cash(String member) {
        return entriesOf(member).mapToLong(Entry::cash).sum();
    }

    /** The symbols with an entry for this member, from A to Z. */
    List<String> symbols(String member) {
        return entriesOf(member).map(Entry::symbol).distinct().sorted().toList();
    }

    /** The members who owe the most cash, the largest debt first. */
    List<String> mostOwing(int count) {
        return entries.stream()
                .map(Entry::member)
                .distinct()
                .map(member -> new Balance(member, cash(member)))
                .filter(balance -> balance.cash() < 0)
                .sorted(Comparator.comparingLong(Balance::cash).thenComparing(Balance::member))
                .limit(count)
                .map(Balance::member)
                .toList();
    }

    private Stream<Entry> entriesOf(String member) {
        return entries.stream().filter(e -> e.member().equals(member));
    }
}
