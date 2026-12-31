import java.util.*;

class OneLetterAtATime {
    static List<String> chain(String start, String end, List<String> words) {
        Set<String> known = new HashSet<>(words);
        if (!known.contains(end)) return List.of();
        known.add(start);

        Map<String, Integer> steps = new HashMap<>(Map.of(end, 0)); // word -> fewest changes from there to `end`
        Deque<String> waiting = new ArrayDeque<>(List.of(end));
        while (!waiting.isEmpty() && !steps.containsKey(start)) {
            String word = waiting.remove();
            for (String neighbour : neighbours(word, known)) {
                if (steps.putIfAbsent(neighbour, steps.get(word) + 1) == null) waiting.add(neighbour);
            }
        }
        if (!steps.containsKey(start)) return List.of();

        List<String> best = new ArrayList<>(List.of(start));
        for (int left = steps.get(start) - 1; left >= 0; left--) {
            String next = null; // the first in alphabetical order of all words that are one step closer
            for (String word : neighbours(best.get(best.size() - 1), known)) {
                boolean closer = steps.getOrDefault(word, -1) == left;
                if (closer && (next == null || word.compareTo(next) < 0)) next = word;
            }
            best.add(next);
        }
        return best;
    }

    private static List<String> neighbours(String word, Set<String> known) {
        List<String> found = new ArrayList<>();
        char[] letters = word.toCharArray();
        for (int i = 0; i < letters.length; i++) {
            char original = letters[i];
            for (char letter = 'a'; letter <= 'z'; letter++) {
                if (letter == original) continue;
                letters[i] = letter;
                String changed = new String(letters);
                if (known.contains(changed)) found.add(changed);
            }
            letters[i] = original;
        }
        return found;
    }
}
