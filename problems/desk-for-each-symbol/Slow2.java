// stage: 1
// Finds a rule in the list of its pattern again each time one is removed.
import java.util.*;

class DeskForEachSymbol {
    private final Map<String, String> deskOf = new HashMap<>();
    private final Map<String, String> patternOf = new HashMap<>();
    private final Map<String, List<String>> idsByPattern = new HashMap<>();

    static List<String> desks(List<String> lines) {
        DeskForEachSymbol rules = new DeskForEachSymbol();
        List<String> answers = new ArrayList<>();
        for (String line : lines) {
            String[] words = line.split(" ");
            switch (words[0]) {
                case "ADD" -> rules.add(words[1], words[2], words[3]);
                case "REMOVE" -> rules.idsByPattern.get(rules.patternOf.get(words[1])).remove(words[1]);
                case "ASK" -> answers.add(rules.deskFor(words[1]));
                default -> throw new IllegalArgumentException(line);
            }
        }
        return answers;
    }

    private void add(String id, String pattern, String desk) {
        deskOf.put(id, desk);
        patternOf.put(id, pattern);
        idsByPattern.computeIfAbsent(pattern, p -> new ArrayList<>()).add(id);
    }

    private String deskFor(String symbol) {
        String desk = newestDesk(symbol);
        for (int length = symbol.length(); desk == null && length >= 0; length--) {
            desk = newestDesk(symbol.substring(0, length) + "*"); // the most specific first
        }
        return desk == null ? "-" : desk;
    }

    /** The desk of the live rule with this pattern that was added last, or null. */
    private String newestDesk(String pattern) {
        List<String> ids = idsByPattern.get(pattern);
        if (ids == null) return null;
        return ids.isEmpty() ? null : deskOf.get(ids.get(ids.size() - 1));
    }
}
