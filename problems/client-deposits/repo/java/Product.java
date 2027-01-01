/** What contracts on the same goods have in common. */
class Product {
    private final long rate;
    private final long spread;

    /** The rate is for a lot on its own, the spread for a bought and a sold lot together. */
    Product(long rate, long spread) {
        this.rate = rate;
        this.spread = spread;
    }

    long need(long bought, long sold) {
        return Math.min(bought, sold) * spread + Math.abs(bought - sold) * rate;
    }
}
