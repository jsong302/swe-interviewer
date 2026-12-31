/** An order as the trader gave it. */
class Order {
    final Side side;
    final long quantity;
    final long limit;

    Order(Side side, long quantity, long limit) {
        this.side = side;
        this.quantity = quantity;
        this.limit = limit;
    }
}
