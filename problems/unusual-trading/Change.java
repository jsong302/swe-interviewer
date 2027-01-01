import java.util.*;

class StoreDown extends RuntimeException {}

record Key(String symbol, long day, int minute) {}

/** A database table with one row for each symbol, day and minute with trades. */
class VolumeStore {
    boolean down;
    private final Map<Key, Long> rows = new HashMap<>();

    void save(String symbol, long day, int minute, long volume) {
        check();
        rows.put(new Key(symbol, day, minute), volume);
    }

    List<Long> volumes(String symbol, int minute, long firstDay, long lastDay) {
        check();
        List<Long> found = new ArrayList<>();
        for (long day = firstDay; day <= lastDay; day++) {
            Long volume = rows.get(new Key(symbol, day, minute));
            if (volume != null) found.add(volume);
        }
        return found;
    }

    private void check() {
        if (down) throw new StoreDown();
    }
}

/** Tells whether a symbol traded unusually much in the minute that just ended. */
class VolumeAlert {
    private static final int DAYS = 20;

    private final VolumeStore store;
    private final long limit;
    private final long factor;

    VolumeAlert(VolumeStore store, long limit, long factor) {
        this.store = store;
        this.limit = limit;
        this.factor = factor;
    }

    boolean onMinute(String symbol, long day, int minute, long volume) {
        store.save(symbol, day, minute, volume);
        List<Long> past = store.volumes(symbol, minute, day - DAYS, day);
        if (past.isEmpty()) return volume > limit;
        long total = past.stream().mapToLong(Long::longValue).sum();
        // volume > factor * average, without rounding
        return volume * past.size() > factor * total;
    }
}

class Harness {
    private final VolumeStore store = new VolumeStore();
    private final VolumeAlert alert;
    private final long today;

    /** Each row is a symbol, a day, a minute and a volume. */
    Harness(long limit, long factor, List<List<Object>> rows, long today, boolean down) {
        for (List<Object> row : rows) {
            store.save((String) row.get(0), number(row.get(1)), (int) number(row.get(2)), number(row.get(3)));
        }
        alert = new VolumeAlert(store, limit, factor);
        this.today = today;
        store.down = down;
    }

    void storeDown(boolean down) { store.down = down; }

    /** Whether an alert went out. */
    boolean minute(String symbol, int minute, long volume) {
        try {
            return alert.onMinute(symbol, today, minute, volume);
        } catch (StoreDown e) {
            return false;
        }
    }

    private static long number(Object value) { return ((Number) value).longValue(); }
}
