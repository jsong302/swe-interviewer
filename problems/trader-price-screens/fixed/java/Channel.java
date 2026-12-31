import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Follows the message numbers of one channel. */
class Channel {
    enum Arrival { NEXT, AFTER_GAP, OLD }

    private final List<String> symbols = new ArrayList<>();
    private long last;
    private long lastMissing;

    void add(String symbol) {
        symbols.add(symbol);
    }

    List<String> symbols() {
        return Collections.unmodifiableList(symbols);
    }

    /** The highest number that never came. */
    long lastMissing() {
        return lastMissing;
    }

    Arrival arrive(long number) {
        if (number <= last) {
            return Arrival.OLD;
        }
        boolean afterGap = number > last + 1;
        if (afterGap) {
            lastMissing = number - 1;
        }
        last = number;
        return afterGap ? Arrival.AFTER_GAP : Arrival.NEXT;
    }
}
