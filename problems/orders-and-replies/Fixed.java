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
    private static final System.Logger LOG = System.getLogger("desk");
    private static final int CANCELS_PER_TIMER = 5;  // the timer runs ten times a second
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
        if (stopped || order == null || order.status == Status.SENT) return false;
        gateway.change(id, size);
        return true;
    }

    void stop() {
        stopped = true;
        showProgress();
    }

    void onTimer() {
        if (stopped) sendCancels();
    }

    void onAccepted(String id) {
        orders.get(id).status = Status.OPEN;
    }

    void onFinished(String id) {
        orders.remove(id);
        if (stopped) showProgress();
    }

    private void sendCancels() {
        int sent = 0;
        int failed = 0;
        for (Map.Entry<String, Order> entry : orders.entrySet()) {
            if (sent == CANCELS_PER_TIMER) break;
            if (entry.getValue().status != Status.OPEN) continue;
            try {
                gateway.cancel(entry.getKey());
                entry.getValue().status = Status.CANCELLING;
                sent++;
            } catch (GatewayException e) {
                failed++;
            }
        }
        if (failed > 0) LOG.log(System.Logger.Level.DEBUG, "{0} cancels failed, will try again", failed);
    }

    private void showProgress() {
        screen.show(orders.isEmpty() ? "STOPPED" : "STOPPING");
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
        desk.stop();
    }

    void timer() { desk.onTimer(); }

    void accepted(String id) { desk.onAccepted(id); }

    void finished(String id) { desk.onFinished(id); }

    void failCancels(int count) { failures = count; }

    List<String> cancels() { return cancels.stream().sorted().toList(); }

    String screen() { return shown; }
}
