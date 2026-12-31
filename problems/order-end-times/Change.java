import java.io.IOException;
import java.util.*;

interface JournalFile {
    void write(String fill);

    void flush() throws IOException;
}

class FillJournal {
    private static final System.Logger LOG = System.getLogger("journal");
    private final JournalFile file;
    private final int capacity;
    private volatile List<String> pending = new ArrayList<>();
    private volatile int waiting;
    private volatile boolean closed;

    FillJournal(JournalFile file, int capacity) {
        this.file = file;
        this.capacity = capacity;
    }

    boolean add(String fill) {
        if (closed || waiting >= capacity) return false;
        waiting++;
        pending.add(fill);
        return true;
    }

    void run() throws InterruptedException {
        while (!closed) {
            drain();
            Thread.sleep(10);
        }
    }

    void drain() {
        List<String> batch = pending;
        pending = new ArrayList<>();
        try {
            for (String fill : batch) {
                file.write(fill);
                file.flush();
            }
        } catch (IOException e) {
            LOG.log(System.Logger.Level.ERROR, "journal write failed", e);
        }
        waiting -= batch.size();
    }

    void close() {
        closed = true;
    }
}

/** Only drives the journal with a pretend file, from one thread. */
class JournalScript implements JournalFile {
    private final FillJournal journal;
    private List<String> unsaved = new ArrayList<>();
    private final List<String> saved = new ArrayList<>();
    private int flushes;
    private int failures;

    JournalScript(int capacity) { journal = new FillJournal(this, capacity); }

    public void write(String fill) { unsaved.add(fill); }

    public void flush() throws IOException {
        flushes++;
        List<String> lines = unsaved;
        unsaved = new ArrayList<>();
        if (failures > 0) {
            failures--;
            throw new IOException("disk full");
        }
        saved.addAll(lines);
    }

    boolean add(String fill) { return journal.add(fill); }

    void drain() { journal.drain(); }

    void close() throws Exception { journal.close(); }

    void failFlushes(int count) { failures = count; }

    List<String> saved() { return saved; }

    int flushes() { return flushes; }
}
