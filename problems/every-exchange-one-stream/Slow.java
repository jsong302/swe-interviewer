// stage: 1
// Looks at every waiting message again after each row.
import java.util.*;

class ExchangeStream {
    private record Message(long sent, int exchange, int number) {}

    private static final Comparator<Message> TIME_ORDER =
            Comparator.comparingLong(Message::sent).thenComparingInt(Message::exchange).thenComparingInt(Message::number);

    static List<int[]> merge(int exchanges, long[][] arrivals) {
        int[][] delivered = new int[exchanges][2];
        List<Map<Integer, Long>> arrived = new ArrayList<>();
        Message[] toCome = new Message[exchanges];
        for (int e = 0; e < exchanges; e++) {
            arrived.add(new HashMap<>());
            toCome[e] = new Message(0, e, 1);
        }
        List<Message> waiting = new ArrayList<>();
        List<int[]> stream = new ArrayList<>();
        for (int step = 0; step < arrivals.length; step++) {
            int exchange = (int) arrivals[step][0], number = (int) arrivals[step][2];
            delivered[exchange][(int) arrivals[step][1]] = number;
            Map<Integer, Long> known = arrived.get(exchange);
            if (known.putIfAbsent(number, arrivals[step][3]) == null) waiting.add(new Message(arrivals[step][3], exchange, number));
            int missing = toCome[exchange].number, both = Math.min(delivered[exchange][0], delivered[exchange][1]);
            long latest = toCome[exchange].sent;
            for (; known.containsKey(missing) || missing <= both; missing++) latest = known.getOrDefault(missing, latest);
            toCome[exchange] = new Message(latest, exchange, missing);

            Message limit = Collections.min(Arrays.asList(toCome), TIME_ORDER);
            boolean isLast = step == arrivals.length - 1;
            List<Message> ready = new ArrayList<>(), rest = new ArrayList<>();
            for (Message m : waiting) (isLast || TIME_ORDER.compare(m, limit) < 0 ? ready : rest).add(m);
            ready.sort(TIME_ORDER);
            for (Message m : ready) stream.add(new int[] {m.exchange, m.number, step});
            waiting = rest;
        }
        return stream;
    }
}
