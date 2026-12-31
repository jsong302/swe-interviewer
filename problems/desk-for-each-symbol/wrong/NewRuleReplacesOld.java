// stage: 1
// The older rule cannot come back when the newer one ends.
import java.util.*;

class DeskForEachSymbol {
    private final Map<String, String> deskOf = new HashMap<>(); // live rules only: id -> desk
    // The rule added last is on top. Ended rules leave when they come to the top.
    private final Map<String, Deque<String>> idsByPattern = new HashMap<>();

    static List<String> desks(List<String> lines) {
        DeskForEachSymbol rules = new DeskForEachSymbol();
        List<String> answers = new ArrayList<>();
        for (String line : lines) {
            String[] words = line.split(" ");
            switch (words[0]) {
                case "ADD" -> rules.add(words[1], words[2], words[3]);
                case "REMOVE" -> rules.deskOf.remove(words[1]);
                case "ASK" -> answers.add(rules.deskFor(words[1]));
                default -> throw new IllegalArgumentException(line);
            }
        }
        return answers;
    }

    private void add(String id, String pattern, String desk) {
        deskOf.put(id, desk);
        idsByPattern.put(pattern, new ArrayDeque<>(List.of(id)));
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
        Deque<String> ids = idsByPattern.get(pattern);
        if (ids == null) return null;
        while (!ids.isEmpty() && !deskOf.containsKey(ids.peek())) ids.pop();
        return ids.isEmpty() ? null : deskOf.get(ids.peek());
    }
}
