// stage: 1
import java.util.*;
import java.util.stream.IntStream;

/** Splits large trades among the accounts they were made for, piece by piece. */
class TradeSplitter {
    private static final class Trade {
        final List<String> accounts;
        final long[] wanted;  // units each account asked for
        final long total;
        final long[] given;
        final long[] lost;  // what rounding down took from each, in parts of a unit
        long waiting;  // traded, but not given to an account yet

        Trade(List<String> accounts, long[] wanted) {
            this.accounts = accounts;
            this.wanted = wanted;
            this.total = Arrays.stream(wanted).sum();
            this.given = new long[wanted.length];
            this.lost = new long[wanted.length];
        }
    }

    private final Map<String, Trade> trades = new HashMap<>();
    private final Map<String, Long> held = new HashMap<>();  // account -> units from all trades

    void start(String tradeId, List<String> accounts, long[] wanted) {
        trades.put(tradeId, new Trade(accounts, wanted));
    }

    long[] traded(String tradeId, long qty) {
        Trade trade = trades.get(tradeId);
        trade.waiting += qty;
        long[] parts = new long[trade.wanted.length];
        for (int i = 0; i < parts.length; i++) {
            long exact = trade.waiting * trade.wanted[i];  // in parts of a unit, total to a unit
            parts[i] = exact / trade.total;
            trade.lost[i] = exact % trade.total;
        }
        long left = trade.waiting - Arrays.stream(parts).sum();
        IntStream.range(0, parts.length).boxed()
                .sorted(Comparator.comparingLong((Integer i) -> trade.lost[i]).reversed())
                .limit(left)
                .forEach(i -> parts[i]++);
        return give(trade, parts);
    }

    long[] finish(String tradeId) {
        Trade trade = trades.remove(tradeId);
        long[] parts = new long[trade.wanted.length];
        IntStream.range(0, parts.length).boxed()
                .sorted(Comparator.comparingLong((Integer i) -> trade.lost[i]).reversed())
                .limit(trade.waiting)
                .forEach(i -> parts[i] = 1);
        return give(trade, parts);
    }

    long[] given(String tradeId) {
        return trades.get(tradeId).given.clone();
    }

    long waiting(String tradeId) {
        return trades.get(tradeId).waiting;
    }

    long holding(String account) {
        return held.getOrDefault(account, 0L);
    }

    private long[] give(Trade trade, long[] parts) {
        for (int i = 0; i < parts.length; i++) {
            trade.given[i] += parts[i];
            trade.waiting -= parts[i];
            held.merge(trade.accounts.get(i), parts[i], Long::sum);
        }
        return parts;
    }
}
