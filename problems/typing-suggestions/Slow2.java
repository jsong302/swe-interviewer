// stage: 2
import java.util.*;

/** Keeps the phrases of each start together, and looks through them for each question. */
class Suggestions {
    private static final class Phrase {
        final String text;
        long times = 0;

        Phrase(String text) { this.text = text; }

        boolean isBetterThan(Phrase other) {
            return times != other.times ? times > other.times : text.compareTo(other.text) < 0;
        }
    }

    private final Map<String, Phrase> phrases = new HashMap<>();
    private final Map<String, List<Phrase>> byStart = new HashMap<>();

    void used(String text, long more) {
        Phrase phrase = phrases.get(text);
        if (phrase == null) {
            phrase = new Phrase(text);
            phrases.put(text, phrase);
            for (int end = 1; end <= text.length(); end++) {
                byStart.computeIfAbsent(text.substring(0, end), start -> new ArrayList<>()).add(phrase);
            }
        }
        phrase.times += more;
    }

    List<String> suggest(String start) {
        List<Phrase> best = new ArrayList<>();
        for (Phrase phrase : byStart.getOrDefault(start, List.of())) {
            if (best.size() == 4 && !phrase.isBetterThan(best.get(3))) continue;
            if (best.size() == 4) best.remove(3);
            int place = best.size();
            while (place > 0 && phrase.isBetterThan(best.get(place - 1))) place--;
            best.add(place, phrase);
        }
        return best.stream().map(phrase -> phrase.text).toList();
    }
}
