/** The part of an order that went to one venue. */
class Child {
    final int number;
    final Order order;
    final Venue venue;
    final long quantity;
    final long price;

    private long filled;
    /** What the venue filled altogether, known once it is done. */
    private Long total;

    Child(int number, Order order, Venue venue, long quantity, long price) {
        this.number = number;
        this.order = order;
        this.venue = venue;
        this.quantity = quantity;
        this.price = price;
    }

    boolean isDone() {
        return total != null;
    }

    /** Shares that may still be reported as filled. */
    long open() {
        return (total == null ? quantity : total) - filled;
    }

    void fill(long shares) {
        filled += shares;
    }

    /** Returns false, and changes nothing, if the total makes no sense or the child is done already. */
    boolean finish(long total) {
        if (isDone() || total < filled || total > quantity) {
            return false;
        }
        this.total = total;
        return true;
    }

    @Override
    public String toString() {
        return number + " " + venue.name + " " + quantity + " " + price;
    }
}
