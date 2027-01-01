import java.util.*;
import java.util.concurrent.ConcurrentLinkedQueue;

class StoreDown extends RuntimeException {}

record Key(String symbol, long day, int minute) {}

record Row(String symbol, long day, int minute, long volume) {}

record SymbolMinute(String symbol, int minute) {}

/** A database table with one row for each symbol, day and minute with trades. */
class VolumeStore {
    boolean down;
    private final Map<Key, Long> rows = new HashMap<>();

    void save(String symbol, long day, int minute, long volume) {
        check();
        rows.put(new Key(symbol, day, minute), volume);
    }

    /** One query: the volume of each symbol and minute, added up over these days. */
    Map<SymbolMinute, Long> totals(long firstDay, long lastDay) {
        check();
        Map<SymbolMinute, Long> totals = new HashMap<>();
        rows.forEach((key, volume) -> {
            if (firstDay <= key.day() && key.day() <= lastDay) {
                totals.merge(new SymbolMinute(key.symbol(), key.minute()), volume, Long::sum);
            }
        });
        return totals;
    }

    private void check() {
        if (down) throw new StoreDown();
    }
}

/** In the service another thread empties it into the store, and keeps a row until it is saved. */
class SaveQueue {
    private final Queue<Row> rows = new ConcurrentLinkedQueue<>();

    void put(Row row) { rows.add(row); }
}

/** Tells whether a symbol traded unusually much in the minute that just ended. */
class VolumeAlert {
    private static final int DAYS = 20;

    private final VolumeStore store;
    private final long limit;
    private final long factor;
    private final SaveQueue queue;
    private volatile Map<SymbolMinute, Long> totals = Map.of();  // volume of the last DAYS days together

    VolumeAlert(VolumeStore store, SaveQueue queue, long limit, long factor) {
        this.store = store;
        this.queue = queue;
        this.limit = limit;
        this.factor = factor;
    }

    /**
     * Whether the totals for this day are loaded. The thread that saves the rows calls this before trading starts,
     * after the last rows of the day before, and then every 30 seconds until it returns true.
     */
    boolean load(long day) {
        try {
            totals = store.totals(day - DAYS, day - 1);
            return true;
        } catch (StoreDown e) {
            totals = Map.of();  // the fixed limit decides until a load works
            return false;
        }
    }

    boolean onMinute(String symbol, long day, int minute, long volume) {
        queue.put(new Row(symbol, day, minute, volume));
        long total = totals.getOrDefault(new SymbolMinute(symbol, minute), 0L);
        if (total == 0) return volume > limit;
        // volume > factor * average, without rounding. A day without trades counts as 0.
        return volume * DAYS > factor * total;
    }
}

class Harness {
    private final VolumeStore store = new VolumeStore();
    private final VolumeAlert alert;
    private final long today;
    private boolean loaded;

    /** Each row is a symbol, a day, a minute and a volume. */
    Harness(long limit, long factor, List<List<Object>> rows, long today, boolean down) {
        for (List<Object> row : rows) {
            store.save((String) row.get(0), number(row.get(1)), (int) number(row.get(2)), number(row.get(3)));
        }
        alert = new VolumeAlert(store, new SaveQueue(), limit, factor);
        this.today = today;
        storeDown(down);
    }

    void storeDown(boolean down) {
        store.down = down;
        loaded = loaded || alert.load(today);
    }

    /** Whether an alert went out. */
    boolean minute(String symbol, int minute, long volume) {
        return alert.onMinute(symbol, today, minute, volume);
    }

    private static long number(Object value) { return ((Number) value).longValue(); }
}
