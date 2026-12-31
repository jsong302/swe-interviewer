import java.util.*;

class OutboundQueue {
    /** One message waiting to go to the exchange. Numbers run 1, 2, 3, ... through the day. */
    private record Message(String id, int kind, long added, long number) {}

    private final long maxWait;
    private long now;
    private long count;
    private final Map<String, Message> waiting = new LinkedHashMap<>();
    private final PriorityQueue<Message> queue = new PriorityQueue<>(this::compare);

    OutboundQueue(long maxWait) {
        this.maxWait = maxWait;
    }

    private boolean isLate(Message m) {
        return now - m.added() > maxWait;
    }

    /** Negative when a goes before b. */
    private int compare(Message a, Message b) {
        if (isLate(a) != isLate(b)) return isLate(a) ? -1 : 1;
        if (!isLate(a) && a.kind() != b.kind()) return Integer.compare(a.kind(), b.kind());
        return Long.compare(a.number(), b.number());
    }

    boolean add(String id, int kind, long now) {
        this.now = now;
        if (waiting.containsKey(id)) return false;
        Message message = new Message(id, kind, now, ++count);
        waiting.put(id, message);
        queue.add(message);
        return true;
    }

    boolean withdraw(String id) {
        return waiting.remove(id) != null;
    }

    String next(long now) {
        this.now = now;
        while (!queue.isEmpty()) {
            Message message = queue.poll();
            // Withdrawn messages stay in the queue until they reach the front.
            if (waiting.get(message.id()) == message) {
                waiting.remove(message.id());
                return message.id();
            }
        }
        return null;
    }

    long oldestWait(long now) {
        for (Message message : waiting.values()) return now - message.added();
        return 0;
    }
}
