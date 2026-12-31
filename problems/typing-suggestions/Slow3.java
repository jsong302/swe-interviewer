// stage: 3
import java.util.*;

/** Keeps the four best phrases of each start, and looks through all of its phrases when one of the four gets worse. */
class Suggestions {
    private static final class Phrase {
        final String text;
        long times = 0;
        boolean blocked = false;

        Phrase(String text) { this.text = text; }

        boolean isShown() { return times > 0 && !blocked; }

        boolean isBetterThan(Phrase other) {
            return times != other.times ? times > other.times : text.compareTo(other.text) < 0;
        }
    }

    private static final class Start {
        final List<Phrase> all = new ArrayList<>(), best = new ArrayList<>();

        void consider(Phrase phrase) {
            if (!phrase.isShown() || best.size() == 4 && !phrase.isBetterThan(best.get(3))) return;
            int place = best.size();
            while (place > 0 && phrase.isBetterThan(best.get(place - 1))) place--;
            best.add(place, phrase);
            if (best.size() > 4) best.remove(4);
        }
    }

    private final Map<String, Phrase> phrases = new HashMap<>();
    private final Map<String, Start> starts = new HashMap<>();

    void used(String text, long more) {
        phraseOf(text).times += more;
        better(text);
    }

    List<String> suggest(String start) {
        return starts.getOrDefault(start, new Start()).best.stream().map(phrase -> phrase.text).toList();
    }

    void reduce(String text, long fewer) {
        Phrase phrase = phraseOf(text);
        phrase.times = Math.max(0, phrase.times - fewer);
        worse(text);
    }

    void block(String text) {
        phraseOf(text).blocked = true;
        worse(text);
    }

    void unblock(String text) {
        phraseOf(text).blocked = false;
        better(text);
    }

    private Phrase phraseOf(String text) {
        Phrase phrase = phrases.get(text);
        if (phrase == null) {
            phrase = new Phrase(text);
            phrases.put(text, phrase);
            for (int end = 1; end <= text.length(); end++) {
                starts.computeIfAbsent(text.substring(0, end), start -> new Start()).all.add(phrase);
            }
        }
        return phrase;
    }

    private void better(String text) {
        Phrase phrase = phraseOf(text);
        for (int end = 1; end <= text.length(); end++) {
            Start start = starts.get(text.substring(0, end));
            start.best.remove(phrase);
            start.consider(phrase);
        }
    }

    private void worse(String text) {
        Phrase phrase = phraseOf(text);
        for (int end = 1; end <= text.length(); end++) {
            Start start = starts.get(text.substring(0, end));
            if (!start.best.contains(phrase)) continue;
            start.best.clear();
            start.all.forEach(start::consider);
        }
    }
}
