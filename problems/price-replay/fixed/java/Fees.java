/** What the broker charges. */
class Fees {
    private final long rate;
    private final long minimum;

    Fees(long rate, long minimum) {
        this.rate = rate;
        this.minimum = minimum;
    }

    /** Brings the fee of an order up to date after a trade, and returns what was added. */
    long charge(Order order) {
        long added = Math.max(minimum, rate * order.traded()) - order.fee();
        order.addFee(added);
        return added;
    }
}
