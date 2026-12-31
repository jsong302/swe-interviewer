import java.util.Locale;

/** The side of our own order. */
enum Side {
    BUY,
    SELL;

    static Side of(String text) {
        return valueOf(text.toUpperCase(Locale.ROOT));
    }

    boolean accepts(long price, long limit) {
        return this == BUY ? price <= limit : price >= limit;
    }

    /** What one share costs a buyer, or brings a seller, in hundredths of a cent. */
    long afterFee(long price, long fee) {
        return price * 100 + (this == BUY ? fee : -fee);
    }
}
