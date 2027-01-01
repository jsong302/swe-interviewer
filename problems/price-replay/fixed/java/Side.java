import java.util.Locale;

/** The side of an order. */
enum Side {
    BUY(1),
    SELL(-1);

    final int sign;

    Side(int sign) {
        this.sign = sign;
    }

    static Side of(String text) {
        return valueOf(text.toUpperCase(Locale.ROOT));
    }
}
