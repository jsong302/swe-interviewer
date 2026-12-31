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
    private final Object writer = new Object(); // one writer at a time: run() or close()
    private final List<String> pending = new ArrayList<>(); // accepted and not yet saved, guarded by itself
    private volatile boolean closed;

    FillJournal(JournalFile file, int capacity) {
        this.file = file;
        this.capacity = capacity;
    }

    boolean add(String fill) {
        synchronized (pending) {
            if (closed || pending.size() >= capacity) return false;
            return pending.add(fill);
        }
    }

    void run() throws InterruptedException {
        while (!closed) {
            drain();
            Thread.sleep(10);
        }
    }

    /** Saves what is waiting. Fills leave the list only once they are saved. */
    boolean drain() {
        synchronized (writer) {
            List<String> batch;
            synchronized (pending) {
                batch = List.copyOf(pending);
            }
            if (batch.isEmpty()) return true;
            try {
                for (String fill : batch) {
                    file.write(fill);
                }
                file.flush();
            } catch (IOException e) {
                LOG.log(System.Logger.Level.ERROR, batch.size() + " fills still waiting", e);
                return false;
            }
            synchronized (pending) {
                pending.subList(0, batch.size()).clear();
            }
            return true;
        }
    }

    void close() throws IOException {
        synchronized (pending) {
            closed = true;
        }
        if (!drain()) throw new IOException("closed with unsaved fills");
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
