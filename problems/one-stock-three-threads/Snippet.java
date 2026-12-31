import java.util.function.LongConsumer;

/** The best prices of one stock, in cents. */
class TopOfBook {
    private long bid;
    private long ask;
    private volatile long messages;
    private boolean stopped;

    /** Called by the price thread. */
    void onQuote(long newBid, long newAsk) {
        bid = newBid;
        ask = newAsk;
        messages++;
    }

    /** Called by the trade thread. */
    void onTrade() {
        messages++;
    }

    /** Run by the screen thread. Shows the gap between the two prices. */
    void watch(LongConsumer screen) {
        while (!stopped) {
            screen.accept(ask - bid);
        }
    }

    void stop() {
        stopped = true;
    }

    long messages() {
        return messages;
    }
}
