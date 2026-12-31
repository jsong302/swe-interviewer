// stage: 1
// Drops late quotes only when it finds the last one, but then searches a list that is no longer in order.
import java.util.*;

class PriceAtTradeTime {
    private record Quote(int made, int arrived, int price) {}

    static int[] prices(int[][] quotes, int[][] trades, int oldest) {
        // For each symbol, only the quotes that were the last one at the moment they arrived.
        Map<Integer, List<Quote>> lastQuotes = new HashMap<>();
        for (int[] row : quotes) {
            Quote quote = new Quote(row[1], row[2], row[3]);
            List<Quote> known = lastQuotes.computeIfAbsent(row[0], symbol -> new ArrayList<>());
            known.add(quote);
        }

        int[] answers = new int[trades.length];
        for (int i = 0; i < trades.length; i++) {
            int symbol = trades[i][0], time = trades[i][1];
            List<Quote> quotesOfSymbol = lastQuotes.getOrDefault(symbol, List.of());
            int arrivedByThen = countArrived(quotesOfSymbol, time);
            Quote last = arrivedByThen == 0 ? null : quotesOfSymbol.get(arrivedByThen - 1);
            answers[i] = last != null && time - last.made() <= oldest ? last.price() : -1;
        }
        return answers;
    }

    /** How many of the quotes, which are in the order they arrived, were there at `time`. */
    private static int countArrived(List<Quote> quotes, int time) {
        int low = 0, high = quotes.size();
        while (low < high) {
            int middle = (low + high) >>> 1;
            if (quotes.get(middle).arrived() <= time) low = middle + 1;
            else high = middle;
        }
        return low;
    }
}
