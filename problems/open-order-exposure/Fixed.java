import java.util.*;
import java.util.logging.*;

class FillWriter {
    private static final Logger log = Logger.getLogger("fills");
    private final Db db;
    private final int maxRows;
    private final long maxWait;
    /** Oldest first. The lock is held only to touch this list, never during an insert. */
    private final List<Pending> pending = new ArrayList<>();

    private record Pending(long time, long fill) {}

    FillWriter(Db db, int maxRows, long maxWait) {
        this.db = db;
        this.maxRows = maxRows;
        this.maxWait = maxWait;
    }

    synchronized void onFill(long fill, long now) {
        pending.add(new Pending(now, fill));
    }

    void onTimer(long now) {
        while (isDue(now) && writeBatch()) {}
    }

    private synchronized boolean isDue(long now) {
        return pending.size() >= maxRows || !pending.isEmpty() && now - pending.get(0).time() >= maxWait;
    }

    private synchronized List<Long> firstRows() {
        return pending.stream().limit(maxRows).map(Pending::fill).toList();
    }

    private synchronized void dropFirst(int count) {
        pending.subList(0, count).clear();
    }

    private boolean writeBatch() {
        List<Long> rows = firstRows();
        try {
            db.insert(rows);
        } catch (DbException e) {
            log.warning("insert of " + rows.size() + " fills failed, will retry: " + e.getMessage());
            return false;
        }
        dropFirst(rows.size());
        return true;
    }

    void close() {
        while (!firstRows().isEmpty() && writeBatch()) {}
        if (!firstRows().isEmpty()) log.severe("closing with fills not stored: " + pending);
        db.close();
    }
}

class DbException extends Exception {
    DbException(String message) { super(message); }
}

class Db {
    final List<Long> rows = new ArrayList<>();
    final int maxRows;
    int failures;

    Db(int maxRows) { this.maxRows = maxRows; }

    void insert(List<Long> more) throws DbException {
        if (failures > 0 || more.size() > maxRows) {
            failures--;
            throw new DbException("not available");
        }
        rows.addAll(more);
    }

    void close() {}
}

class Harness {
    private final Db db;
    private final FillWriter writer;

    Harness(int maxRows, long maxWait) {
        Logger.getLogger("fills").setLevel(Level.OFF);
        db = new Db(maxRows);
        writer = new FillWriter(db, maxRows, maxWait);
    }

    void fill(long id, long now) { writer.onFill(id, now); }

    void timer(long now) { writer.onTimer(now); }

    void failInserts(int count) { db.failures = count; }

    void close() { writer.close(); }

    List<Long> stored() { return db.rows; }
}
