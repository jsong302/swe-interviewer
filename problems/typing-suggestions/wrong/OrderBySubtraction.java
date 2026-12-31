// stage: 1
import java.util.*;

class Suggestions {
    private static final int SHOWN = 4;

    private record Entry(String phrase, long times) {}

    private static final Comparator<Entry> BEST_FIRST =
            ((Comparator<Entry>) (a, b) -> (int) (b.times() - a.times())).thenComparing(Entry::phrase);

    private final Map<String, Long> times = new HashMap<>(); // phrase -> how often it was used
    private final Set<String> blocked = new HashSet<>();
    private final Map<String, TreeSet<Entry>> ranked = new HashMap<>(); // start -> all its phrases that may be shown

    void used(String phrase, long more) { setTimes(phrase, timesOf(phrase) + more); }

    List<String> suggest(String start) {
        List<String> shown = new ArrayList<>(SHOWN);
        for (Entry entry : ranked.getOrDefault(start, new TreeSet<>())) {
            if (shown.size() == SHOWN) break;
            shown.add(entry.phrase());
        }
        return shown;
    }

    void reduce(String phrase, long fewer) { setTimes(phrase, Math.max(0, timesOf(phrase) - fewer)); }

    void block(String phrase) {
        takeOut(phrase);
        blocked.add(phrase);
    }

    void unblock(String phrase) {
        if (blocked.remove(phrase)) putIn(phrase);
    }

    private void setTimes(String phrase, long value) {
        takeOut(phrase);
        times.put(phrase, value);
        putIn(phrase);
    }

    private void putIn(String phrase) {
        if (!mayBeShown(phrase)) return;
        Entry entry = new Entry(phrase, timesOf(phrase));
        for (int end = 1; end <= phrase.length(); end++) {
            ranked.computeIfAbsent(phrase.substring(0, end), start -> new TreeSet<>(BEST_FIRST)).add(entry);
        }
    }

    private void takeOut(String phrase) {
        if (!mayBeShown(phrase)) return;
        Entry entry = new Entry(phrase, timesOf(phrase));
        for (int end = 1; end <= phrase.length(); end++) ranked.get(phrase.substring(0, end)).remove(entry);
    }

    private boolean mayBeShown(String phrase) { return timesOf(phrase) > 0 && !blocked.contains(phrase); }

    private long timesOf(String phrase) { return times.getOrDefault(phrase, 0L); }
}
