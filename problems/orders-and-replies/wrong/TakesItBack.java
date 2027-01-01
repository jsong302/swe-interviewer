// stage: 1
import java.util.*;

/** What we know about our orders from the messages of the exchange. */
class OrderTracker {
    /** Asks the exchange to change the size by some amount, or to cancel. */
    private record Request(boolean cancel, long change) {}

    private static final class Order {
        long size;
        long asked;  // the size with all requests so far
        long traded;
        boolean accepted;
        boolean cancelled;
        final Deque<Request> requests = new ArrayDeque<>();  // not answered yet, oldest first

        Order(long size) {
            this.size = size;
            this.asked = size;
        }

        boolean done() {
            return cancelled || traded >= size;
        }

        boolean canAsk() {
            return accepted && !done() && (requests.isEmpty() || !requests.getLast().cancel());
        }
    }

    private final Map<String, Order> orders = new HashMap<>();

    void send(String id, long size) {
        orders.put(id, new Order(size));
    }

    void accepted(String id) {
        orders.get(id).accepted = true;
    }

    void filled(String id, long qty) {
        orders.get(id).traded += qty;
    }

    boolean askChange(String id, long size) {
        Order order = orders.get(id);
        if (!order.canAsk()) return false;
        order.requests.addLast(new Request(false, size - order.asked));
        order.asked = size;
        return true;
    }

    boolean askCancel(String id) {
        Order order = orders.get(id);
        if (!order.canAsk()) return false;
        order.requests.addLast(new Request(true, 0));
        return true;
    }

    void confirmed(String id) {
        Order order = orders.get(id);
        Request request = order.requests.pollFirst();
        if (request == null) return;
        if (request.cancel()) {
            order.cancelled = true;
        } else {
            order.size += request.change();
        }
    }

    void refused(String id) {
        Order order = orders.get(id);
        Request request = order.requests.pollFirst();
        if (request != null && !request.cancel()) order.asked -= request.change();
    }

    long openQty(String id) {
        Order order = orders.get(id);
        return order.done() ? 0 : order.size - order.traded;
    }

    String status(String id) {
        Order order = orders.get(id);
        if (order.done()) return "done";
        if (!order.accepted) return "sent";
        if (!order.requests.isEmpty()) {
            return order.requests.getLast().cancel() ? "cancel requested" : "change requested";
        }
        return order.traded > 0 ? "part filled" : "open";
    }
}
