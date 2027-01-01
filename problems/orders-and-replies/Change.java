import java.util.*;

class GatewayException extends RuntimeException {
    GatewayException(String message) { super(message); }
}

interface Gateway {
    void send(String id, long size);

    void change(String id, long size);

    void cancel(String id);
}

interface Screen {
    void show(String text);
}

enum Status { SENT, OPEN, CANCELLING }

class Order {
    final long size;
    Status status = Status.SENT;

    Order(long size) { this.size = size; }
}

class OrderDesk {
    private final Gateway gateway;
    private final Screen screen;
    private final Map<String, Order> orders = new LinkedHashMap<>();  // until they are finished
    private boolean stopped;

    OrderDesk(Gateway gateway, Screen screen) {
        this.gateway = gateway;
        this.screen = screen;
    }

    boolean place(String id, long size) {
        if (stopped) return false;
        orders.put(id, new Order(size));
        gateway.send(id, size);
        return true;
    }

    boolean change(String id, long size) {
        Order order = orders.get(id);
        if (order == null || order.status == Status.SENT) return false;
        gateway.change(id, size);
        return true;
    }

    void stop() {
        stopped = true;
        orders.forEach((id, order) -> {
            if (order.status == Status.OPEN) {
                order.status = Status.CANCELLING;
                gateway.cancel(id);
            }
        });
        screen.show("STOPPED");
    }

    void onAccepted(String id) {
        orders.get(id).status = Status.OPEN;
    }

    void onFinished(String id) {
        orders.remove(id);
    }
}

/** Only drives the desk with a pretend exchange and screen. */
class DeskScript implements Gateway {
    private final List<String> cancels = new ArrayList<>();
    private int failures;
    private String shown = "TRADING";
    private final OrderDesk desk = new OrderDesk(this, text -> shown = text);

    public void send(String id, long size) {}

    public void change(String id, long size) {}

    public void cancel(String id) {
        if (failures > 0) {
            failures--;
            throw new GatewayException("not connected");
        }
        cancels.add(id);
    }

    boolean place(String id, long size) { return desk.place(id, size); }

    boolean resize(String id, long size) { return desk.change(id, size); }

    void stop() {
        try {
            desk.stop();
        } catch (GatewayException e) {
            // the service writes it to its log and goes on
        }
    }

    void timer() {}

    void accepted(String id) { desk.onAccepted(id); }

    void finished(String id) { desk.onFinished(id); }

    void failCancels(int count) { failures = count; }

    List<String> cancels() { return cancels.stream().sorted().toList(); }

    String screen() { return shown; }
}
