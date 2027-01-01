/** What the broker charges. */
class Fees {
    private final long rate;
    private final long minimum;

    Fees(long rate, long minimum) {
        this.rate = rate;
        this.minimum = minimum;
    }

    /** Adds the fee for shares that an order has just traded, and returns it. */
    long charge(Order order, long quantity) {
        long fee = Math.max(minimum, rate * quantity);
        order.addFee(fee);
        return fee;
    }
}
