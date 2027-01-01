/** One contract and its latest price. */
class Contract {
    final Product product;
    private long price;

    Contract(Product product, long price) {
        this.product = product;
        this.price = price;
    }

    long price() {
        return price;
    }

    void moveTo(long price) {
        this.price = price;
    }
}
