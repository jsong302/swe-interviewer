import java.util.Locale;

/** What a job is doing, in the order in which the counts are given. */
enum State {
    WAITING,
    READY,
    RUNNING,
    DONE,
    FAILED;

    @Override
    public String toString() {
        return name().toLowerCase(Locale.ROOT);
    }
}
