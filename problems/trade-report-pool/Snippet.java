import java.util.concurrent.*;

record Trade(long id, String client, long value) {}

/** Other services, reached over the network. */
interface Services {
    String address(String client) throws Exception;

    void send(String address, Trade trade) throws Exception;
}

/** Tells clients about their trades. */
class TradeReports {
    private final ExecutorService pool = Executors.newFixedThreadPool(4);
    private final Services services;

    TradeReports(Services services) {
        this.services = services;
    }

    /** Called by the thread that reads trades from the exchange. */
    void onTrade(Trade trade) {
        pool.submit(() -> report(trade));
    }

    private boolean report(Trade trade) throws Exception {
        Future<String> address = pool.submit(() -> services.address(trade.client()));
        services.send(address.get(), trade);
        return true;
    }
}
