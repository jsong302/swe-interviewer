import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** The order book of one symbol, and whether we can trust it. */
class Book {
    private final String symbol;
    private final Levels bids = new Levels(Comparator.reverseOrder());
    private final Levels asks = new Levels(Comparator.naturalOrder());
    private final List<Message> kept = new ArrayList<>();
    private boolean sure = true;
    private long snapshotNumber;

    Book(String symbol) {
        this.symbol = symbol;
    }

    void onMessage(Message message) {
        if (message instanceof Message.Clear) {
            sure = true;  // an empty book is a known book
            kept.clear();
        }
        if (sure) {
            apply(message);
        } else {
            kept.add(message);
        }
    }

    void onGap() {
        sure = false;
    }

    boolean onSnapshot(long number, long[][] newBids, long[][] newAsks) {
        if (sure) {
            return false;
        }
        bids.replace(newBids);
        asks.replace(newAsks);
        snapshotNumber = number;
        sure = true;
        kept.forEach(this::apply);
        kept.clear();
        return true;
    }

    Quote quote() {
        return sure ? new Quote(symbol, true, bids.best(), asks.best()) : Quote.unsure(symbol);
    }

    private void apply(Message message) {
        if (message.number() <= snapshotNumber) {
            return;  // the snapshot had it
        }
        if (message instanceof LevelUpdate update) {
            Levels side = update.side() == LevelUpdate.Side.BID ? bids : asks;
            side.set(update.price(), update.size());
        } else {
            bids.clear();
            asks.clear();
        }
    }
}
