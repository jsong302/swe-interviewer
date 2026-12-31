// stage: 1
// Chooses the alphabetically first word on the way back from the end, so the late words decide and not the early ones.
import java.util.*;

class OneLetterAtATime {
    static List<String> chain(String start, String end, List<String> words) {
        Map<String, Integer> steps = new HashMap<>(Map.of(start, 0));
        Deque<String> waiting = new ArrayDeque<>(List.of(start));
        while (!waiting.isEmpty()) {
            String word = waiting.remove();
            for (String other : words) {
                if (oneApart(word, other) && steps.putIfAbsent(other, steps.get(word) + 1) == null) waiting.add(other);
            }
        }
        if (!steps.containsKey(end)) return List.of();
        LinkedList<String> best = new LinkedList<>(List.of(end));
        while (!best.getFirst().equals(start)) {
            String word = best.getFirst();
            best.addFirst(steps.keySet().stream()
                .filter(other -> oneApart(other, word) && steps.get(other) == steps.get(word) - 1)
                .min(Comparator.naturalOrder()).get());
        }
        return best;
    }

    static boolean oneApart(String a, String b) {
        int different = 0;
        for (int i = 0; i < a.length(); i++) if (a.charAt(i) != b.charAt(i)) different++;
        return different == 1;
    }
}
