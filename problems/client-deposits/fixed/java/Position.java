/** How many lots one client has bought and sold in one product. */
class Position {
    private final Product product;
    private long bought;
    private long sold;

    Position(Product product) {
        this.product = product;
    }

    /** The lots in one of the contracts have changed. */
    void change(long before, long after) {
        bought += Math.max(after, 0) - Math.max(before, 0);
        sold += Math.max(-after, 0) - Math.max(-before, 0);
    }

    long need() {
        return product.need(bought, sold);
    }
}
