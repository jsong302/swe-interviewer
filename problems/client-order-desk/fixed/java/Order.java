/** One client order, from the moment we accept it until nothing more can happen to it. */
class Order {
    enum Side {
        BUY, SELL;

        int sign() {
            return this == BUY ? 1 : -1;
        }
    }

    enum State {
        /** At the exchange. */
        WORKING,
        /** We asked for a cancel, no answer yet. */
        CANCELLING,
        /** Completely filled, or cancelled. */
        DONE
    }

    final String id;
    final String client;
    final String symbol;
    final Side side;
    private long qty;
    private long filled;
    private State state = State.WORKING;

    Order(String id, String client, String symbol, Side side, long qty) {
        this.id = id;
        this.client = client;
        this.symbol = symbol;
        this.side = side;
        this.qty = qty;
    }

    State state() {
        return state;
    }

    void moveTo(State next) {
        state = next;
    }

    long qty() {
        return qty;
    }

    long filled() {
        return filled;
    }

    void resize(long newQty) {
        qty = newQty;
    }

    /** Shares that are not filled yet. */
    long open() {
        return qty - filled;
    }

    void fill(long shares) {
        filled += shares;
        if (open() == 0) {
            state = State.DONE;
        }
    }
}
