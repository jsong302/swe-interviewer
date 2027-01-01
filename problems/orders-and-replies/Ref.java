import java.util.*;

/** What we know about our orders from the messages of the exchange. */
class OrderTracker {
    /** Asks the exchange for a new size, or to cancel. */
    private record Request(boolean cancel, long size) {}

    private static final class Order {
        long size;
        long traded;
        boolean accepted;
        boolean cancelled;
        final Deque<Request> requests = new ArrayDeque<>();  // not answered yet, oldest first

        Order(long size) {
            this.size = size;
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
        order.requests.addLast(new Request(false, size));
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
            order.size = request.size();
        }
    }

    void refused(String id) {
        orders.get(id).requests.pollFirst();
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
