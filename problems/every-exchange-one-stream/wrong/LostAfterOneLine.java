// stage: 1
// Gives a number up as soon as one line has passed it, and drops it if the other line still brings it.
import java.util.*;

class ExchangeStream {
    /** A place in time order. */
    private record Key(long sent, int exchange, int number) implements Comparable<Key> {
        @Override
        public int compareTo(Key other) {
            if (sent != other.sent) return Long.compare(sent, other.sent);
            if (exchange != other.exchange) return Integer.compare(exchange, other.exchange);
            return Integer.compare(number, other.number);
        }
    }

    /** What has arrived from one exchange, and the earliest message that it could still deliver. */
    private static class Exchange {
        private final int[] delivered = new int[2];                 // the highest number from each line
        private final Map<Integer, Long> early = new HashMap<>();   // number -> sent, for messages after a missing one
        private Key toCome;

        Exchange(int index) {
            toCome = new Key(0, index, 1);
        }

        /** Returns whether the message is new. */
        boolean receive(int line, int number, long sent) {
            delivered[line] = number;
            boolean isNew = number >= toCome.number && early.putIfAbsent(number, sent) == null;

            int missing = toCome.number;
            long latest = toCome.sent;
            int passedByBoth = Math.max(delivered[0], delivered[1]);
            while (true) {
                Long arrived = early.remove(missing);
                if (arrived != null) latest = arrived;
                else if (missing > passedByBoth) break; // neither arrived nor lost
                missing++;
            }
            if (missing != toCome.number) toCome = new Key(latest, toCome.exchange, missing);
            return isNew;
        }
    }

    static List<int[]> merge(int exchanges, long[][] arrivals) {
        List<Exchange> sources = new ArrayList<>();
        for (int i = 0; i < exchanges; i++) sources.add(new Exchange(i));

        PriorityQueue<Key> waiting = new PriorityQueue<>();
        List<int[]> stream = new ArrayList<>();
        for (int step = 0; step < arrivals.length; step++) {
            int exchange = (int) arrivals[step][0], line = (int) arrivals[step][1], number = (int) arrivals[step][2];
            long sent = arrivals[step][3];
            if (sources.get(exchange).receive(line, number, sent)) waiting.add(new Key(sent, exchange, number));

            boolean isLast = step == arrivals.length - 1;
            Key limit = earliestToCome(sources);
            while (!waiting.isEmpty() && (isLast || waiting.peek().compareTo(limit) < 0)) {
                Key passed = waiting.poll();
                stream.add(new int[] {passed.exchange, passed.number, step});
            }
        }
        return stream;
    }

    private static Key earliestToCome(List<Exchange> sources) {
        Key earliest = sources.get(0).toCome;
        for (Exchange source : sources) {
            if (source.toCome.compareTo(earliest) < 0) earliest = source.toCome;
        }
        return earliest;
    }
}
