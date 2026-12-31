import java.util.*;
import java.util.logging.*;

class FillWriter {
    private static final Logger log = Logger.getLogger("fills");
    private final Db db;
    private final int maxRows;
    private final long maxWait;
    private List<Long> pending = new ArrayList<>();
    private long lastFill;

    FillWriter(Db db, int maxRows, long maxWait) {
        this.db = db;
        this.maxRows = maxRows;
        this.maxWait = maxWait;
    }

    synchronized void onFill(long fill, long now) {
        pending.add(fill);
        lastFill = now;
        if (pending.size() == maxRows) flush();
    }

    synchronized void onTimer(long now) {
        if (!pending.isEmpty() && now - lastFill >= maxWait) flush();
    }

    private void flush() {
        List<Long> rows = pending;
        pending = new ArrayList<>();
        try {
            db.insert(rows);
        } catch (DbException e) {
            log.warning("insert of " + rows.size() + " fills failed: " + e.getMessage());
        }
    }

    void close() {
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
