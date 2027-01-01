import java.util.ArrayList;
import java.util.List;
import java.util.OptionalLong;

/** Works out what the orders of one symbol trade in a bar. */
class Exchange {
    record Trade(Order order, long quantity, long price) {
        @Override
        public String toString() {
            return order.number + " " + quantity + " " + price;
        }
    }

    private final double fraction;

    Exchange(int share) {
        fraction = share / 100.0;
    }

    List<Trade> match(Book book, Bar bar) {
        List<Trade> trades = new ArrayList<>();
        book.start(bar);
        for (Side side : Side.values()) {
            long available = (long) (bar.volume() * fraction);
            while (available > 0) {
                Order order = book.first(side, bar);
                OptionalLong price = order == null ? OptionalLong.empty() : order.priceIn(bar);
                if (price.isEmpty()) {
                    break;
                }
                long quantity = Math.min(order.left(), available);
                order.trade(quantity);
                available -= quantity;
                trades.add(new Trade(order, quantity, price.getAsLong()));
            }
        }
        return trades;
    }
}
