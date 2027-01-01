/** Counts the events of the night, so that two of them never have the same time. */
class Clock {
    private long now;

    long tick() {
        return ++now;
    }
}
