// stage: 1
// Compares each word with all the words in the list.
import java.util.*;

class OneLetterAtATime {
    static List<String> chain(String start, String end, List<String> words) {
        List<String> sorted = new ArrayList<>(words);
        Collections.sort(sorted);
        Map<String, String> cameFrom = new HashMap<>(Map.of(start, ""));
        Deque<String> waiting = new ArrayDeque<>(List.of(start));
        while (!waiting.isEmpty() && !cameFrom.containsKey(end)) {
            String word = waiting.remove();
            for (String other : sorted) {
                if (oneApart(word, other) && cameFrom.putIfAbsent(other, word) == null) waiting.add(other);
            }
        }
        LinkedList<String> best = new LinkedList<>();
        if (!cameFrom.containsKey(end)) return best;
        for (String word = end; !word.isEmpty(); word = cameFrom.get(word)) best.addFirst(word);
        return best;
    }

    static boolean oneApart(String a, String b) {
        int different = 0;
        for (int i = 0; i < a.length(); i++) if (a.charAt(i) != b.charAt(i)) different++;
        return different == 1;
    }
}
