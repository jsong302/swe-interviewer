import java.math.BigDecimal;
import java.time.LocalTime;
import java.time.temporal.ChronoField;
import java.util.*;

class TwoTradeLogs {
    /** All that must be equal. The price is in ten-thousandths, so that 101.5 and 101.5000 are equal. */
    private record Terms(String symbol, char side, long quantity, long price) {}

    private record Trade(String id, long time, Terms terms) {}

    static List<String> reconcile(List<String> ours, List<String> broker, long tolerance) {
        List<Trade> ourTrades = readOurs(ours);
        List<Trade> brokerTrades = new ArrayList<>();
        for (String line : broker) brokerTrades.add(readBrokerLine(line));

        Map<Terms, Deque<Trade>> waiting = new HashMap<>(); // broker trades not yet taken, earliest first
        for (Trade trade : byTime(brokerTrades)) {
            waiting.computeIfAbsent(trade.terms(), t -> new ArrayDeque<>()).add(trade);
        }

        Set<String> ourMatched = new HashSet<>(), brokerMatched = new HashSet<>();
        for (Trade trade : byTime(ourTrades)) {
            Deque<Trade> candidates = waiting.get(trade.terms());
            if (candidates == null) continue;
            while (!candidates.isEmpty() && candidates.peek().time() < trade.time() - tolerance) {
                candidates.remove(); // too early for this trade, and so for all later ones
            }
            if (!candidates.isEmpty() && candidates.peek().time() <= trade.time() + tolerance) {
                ourMatched.add(trade.id());
                brokerMatched.add(candidates.remove().id());
            }
        }

        List<String> report = new ArrayList<>();
        for (Trade t : ourTrades) if (!ourMatched.contains(t.id())) report.add("MISSING " + t.id());
        for (Trade t : brokerTrades) if (!brokerMatched.contains(t.id())) report.add("EXTRA " + t.id());
        return report;
    }

    /** Sorting is stable, so trades with equal times stay in log order. */
    private static List<Trade> byTime(List<Trade> trades) {
        List<Trade> sorted = new ArrayList<>(trades);
        sorted.sort(Comparator.comparingLong(Trade::time));
        return sorted;
    }

    private static List<Trade> readOurs(List<String> lines) {
        Map<String, Trade> trades = new LinkedHashMap<>();
        for (String line : lines) {
            String[] f = line.split(" ");
            if (f[0].equals("CANCEL")) {
                trades.remove(f[1]);
            } else {
                long time = LocalTime.parse(f[2]).getLong(ChronoField.MILLI_OF_DAY);
                trades.put(f[1], new Trade(f[1], time, terms(f[5], f[3], f[4], f[6])));
            }
        }
        return new ArrayList<>(trades.values());
    }

    private static Trade readBrokerLine(String line) {
        String[] f = line.split(",");
        return new Trade(f[0], Long.parseLong(f[1]), terms(f[2], f[3], f[4], f[5]));
    }

    private static Terms terms(String symbol, String side, String quantity, String price) {
        long priceUnits = new BigDecimal(price).movePointRight(4).longValueExact();
        return new Terms(symbol, side.charAt(0), Long.parseLong(quantity), priceUnits);
    }
}
