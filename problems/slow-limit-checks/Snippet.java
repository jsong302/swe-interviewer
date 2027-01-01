import java.util.concurrent.CompletableFuture;
import java.util.stream.LongStream;

record Order(long id, String client, long value) {}

/** Calls over the network. Each one returns when the answer is there. */
interface Remote {
    long limit(String client);
    void send(Order order);
    void heartbeat();
}

class OrderDesk {
    private final Remote remote;

    OrderDesk(Remote remote) { this.remote = remote; }

    /** Called by the thread that reads orders. The caller logs every failure. */
    CompletableFuture<Void> onOrder(Order order) {
        return CompletableFuture.supplyAsync(() -> remote.limit(order.client()))
                .thenApply(limit -> order.value() <= limit)
                .thenAccept(allowed -> {
                    if (allowed) remote.send(order);
                });
    }
}

class Heartbeats {
    private final Remote remote;

    Heartbeats(Remote remote) { this.remote = remote; }

    /** Called by a timer once a second. */
    void tick() {
        CompletableFuture.runAsync(remote::heartbeat);
    }
}

class RiskScreen {
    /** Called by the thread of the screen. */
    static long total(long[] values) {
        return LongStream.of(values).parallel().sum();
    }
}
