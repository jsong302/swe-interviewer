import java.util.*;

class PictureError extends RuntimeException {}

/** `picture` is the name of its file, empty when there is none. */
record Message(String id, long day, String picture) {}

class Log {
    static void info(String text) {}

    static void warn(String text) {}
}

class MessageStore {
    List<Message> rows = new ArrayList<>();

    List<Message> olderThan(long day, int skip, int limit) {
        return rows.stream().filter(m -> m.day() < day).sorted(Comparator.comparingLong(Message::day)).skip(skip).limit(limit).toList();
    }

    void delete(List<String> ids) { rows.removeIf(m -> ids.contains(m.id())); }
}

class PictureStore {
    final List<String> names = new ArrayList<>();
    final Map<String, Integer> faults = new HashMap<>();  // name -> how many more times it fails

    void delete(String name) {
        int left = faults.getOrDefault(name, 0);
        if (left > 0) {
            faults.put(name, left - 1);
            throw new PictureError();
        }
        names.remove(name);
    }
}

class Cleanup {
    private static final int KEEP_DAYS = 90;
    private static final int BATCH = 500;

    private final MessageStore messages;
    private final PictureStore pictures;
    private final Runnable pause;
    private final int batch;

    Cleanup(MessageStore messages, PictureStore pictures, Runnable pause) {
        this(messages, pictures, pause, BATCH);
    }

    Cleanup(MessageStore messages, PictureStore pictures, Runnable pause, int batch) {
        this.messages = messages;
        this.pictures = pictures;
        this.pause = pause;
        this.batch = batch;
    }

    /** Deletes the messages that are more than KEEP_DAYS days old. Keeps those whose picture cannot be deleted. */
    void run(long today) {
        long firstKept = today - KEEP_DAYS;
        int deleted = 0;
        int kept = 0;
        while (true) {
            List<Message> old = messages.olderThan(firstKept, kept, batch);
            if (old.isEmpty()) break;
            List<String> gone = old.stream().filter(this::deletePicture).map(Message::id).toList();
            messages.delete(gone);
            deleted += gone.size();
            kept += old.size() - gone.size();
            pause.run();  // lets the site write its new messages
        }
        Log.info("deleted " + deleted + " messages, " + kept + " are left for the next run");
    }

    /** Whether the message has no picture any more. */
    private boolean deletePicture(Message message) {
        if (message.picture().isEmpty()) return true;
        try {
            pictures.delete(message.picture());
            return true;
        } catch (PictureError e) {
            Log.warn("message " + message.id() + ": picture not deleted");
            return false;
        }
    }
}

class Harness {
    private final MessageStore store = new MessageStore();
    private final PictureStore files = new PictureStore();
    private final Cleanup cleanup;

    Harness(int batch) {
        cleanup = new Cleanup(store, files, () -> {}, batch);
    }

    void message(String id, long day, String picture) {
        store.rows.add(new Message(id, day, picture));
        if (!picture.isEmpty()) files.names.add(picture);
    }

    void failPicture(String name, int times) { files.faults.put(name, times); }

    void run(long today) {
        cleanup.run(today);
    }

    List<String> messages() { return store.rows.stream().map(Message::id).toList(); }

    List<String> pictures() { return List.copyOf(files.names); }
}
