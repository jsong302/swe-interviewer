import java.util.EnumMap;
import java.util.Map;

/** A place to trade, its terms and what it shows at the moment. */
class Venue {
    record Quote(long price, long size) {}

    final String name;
    private final long fee;
    private final long lot;
    private final Map<Side, Quote> quotes = new EnumMap<>(Side.class);

    Venue(String name, long fee, long lot) {
        this.name = name;
        this.fee = fee;
        this.lot = lot;
    }

    long fee() {
        return fee;
    }

    /** What the venue shows to our orders on a side, or null if it never sent a quote. */
    Quote quote(Side side) {
        return quotes.get(side);
    }

    void show(Side side, Quote quote) {
        quotes.put(side, quote);
    }

    /** Lowers the shown size after a fill. */
    void takeOff(Side side, long price, long quantity) {
        quotes.computeIfPresent(side, (s, quote) ->
                quote.price() == price ? new Quote(price, Math.max(0, quote.size() - quantity)) : quote);
    }

    /** The part of a quantity that can be sent here. */
    long wholeLots(long quantity) {
        return Math.max(0, quantity) / lot * lot;
    }
}
