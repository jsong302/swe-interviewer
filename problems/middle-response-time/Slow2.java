// stage: 3
// Remembers where it found the last answer, and walks from there to the next one.
class ResponseTimes {
    private final long[] counts = new long[100_001];
    private long total;
    private int at;
    private long below; // how many times are shorter than `at`

    void add(int time) { addMany(time, 1); }

    void addMany(int time, long count) {
        counts[time] += count;
        total += count;
        if (time < at) below += count;
    }

    boolean remove(int time) {
        if (counts[time] == 0) return false;
        addMany(time, -1);
        return true;
    }

    Integer middle() { return valueAt((total + 1) / 2); }

    Integer valueAt(long position) {
        if (position < 1 || position > total) return null;
        while (below >= position) below -= counts[--at];
        while (below + counts[at] < position) below += counts[at++];
        return at;
    }
}
