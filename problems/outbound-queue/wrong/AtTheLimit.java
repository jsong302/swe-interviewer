// stage: 1
import java.util.*;

class OutboundQueue {
    /** One message waiting to go to the exchange. Numbers run 1, 2, 3, ... through the day. */
    private record Message(String id, int kind, long added, long number) {}

    private final long maxWait;
    private long count;
    /** Oldest first. */
    private final Map<String, Message> waiting = new LinkedHashMap<>();
    /** Compares only fields that never change, so the heap stays valid as time passes. */
    private final PriorityQueue<Message> queue =
            new PriorityQueue<>(Comparator.comparingInt(Message::kind).thenComparingLong(Message::number));

    OutboundQueue(long maxWait) {
        this.maxWait = maxWait;
    }

    boolean add(String id, int kind, long now) {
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
        // If anything is late, the oldest message is, and it goes first.
        if (oldestWait(now) >= maxWait) {
            String oldest = waiting.keySet().iterator().next();
            waiting.remove(oldest);
            return oldest;
        }
        while (!queue.isEmpty()) {
            Message message = queue.poll();
            // Messages already gone stay in the queue until they reach the front.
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
