import java.util.*;

class OneLongJourney {
    static List<String> journey(String[][] tickets) {
        if (tickets.length == 0) return List.of();
        TreeMap<String, PriorityQueue<String>> onward = new TreeMap<>(); // place -> where its unused tickets lead
        Map<String, Integer> surplus = new HashMap<>();                  // place -> tickets from it minus tickets to it
        for (String[] ticket : tickets) {
            onward.computeIfAbsent(ticket[0], place -> new PriorityQueue<>()).add(ticket[1]);
            surplus.merge(ticket[0], 1, Integer::sum);
            surplus.merge(ticket[1], -1, Integer::sum);
        }

        String start = null;
        for (Map.Entry<String, Integer> entry : surplus.entrySet()) {
            int extra = entry.getValue();
            if (extra <= 0) continue;
            if (extra > 1 || start != null) return List.of();
            start = entry.getKey();
        }
        if (start == null) start = onward.firstKey();

        Deque<String> path = new ArrayDeque<>(List.of(start));
        List<String> finished = new ArrayList<>(); // the journey from its end: places that nothing more leads away from
        while (!path.isEmpty()) {
            PriorityQueue<String> ends = onward.get(path.peek());
            if (ends == null || ends.isEmpty()) finished.add(path.pop());
            else path.push(ends.poll());
        }
        Collections.reverse(finished);
        return finished.size() == tickets.length + 1 ? finished : List.of();
    }
}
