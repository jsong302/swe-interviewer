// stage: 2
import java.util.*;

/** Looks at every phrase for each question. */
class Suggestions {
    private final Map<String, Long> times = new HashMap<>();

    void used(String phrase, long more) { times.merge(phrase, more, Long::sum); }

    List<String> suggest(String start) {
        List<Map.Entry<String, Long>> found = new ArrayList<>();
        for (var entry : times.entrySet()) if (entry.getKey().startsWith(start)) found.add(entry);
        found.sort(Map.Entry.<String, Long>comparingByValue().reversed().thenComparing(Map.Entry.comparingByKey()));
        return found.stream().limit(4).map(Map.Entry::getKey).toList();
    }
}
