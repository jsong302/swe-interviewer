// stage: 1
// Before each ride, checks that all the tickets left can still be used from the place it leads to.
import java.util.*;

class OneLongJourney {
    static List<String> journey(String[][] tickets) {
        if (tickets.length == 0) return List.of();
        TreeMap<String, TreeMap<String, Integer>> onward = new TreeMap<>(); // from -> to -> tickets left
        Map<String, Integer> surplus = new TreeMap<>();
        for (String[] t : tickets) {
            onward.computeIfAbsent(t[0], k -> new TreeMap<>()).merge(t[1], 1, Integer::sum);
            surplus.merge(t[0], 1, Integer::sum);
            surplus.merge(t[1], -1, Integer::sum);
        }
        String here = null;
        for (String place : surplus.keySet()) {
            if (surplus.get(place) <= 0) continue;
            if (surplus.get(place) > 1 || here != null) return List.of();
            here = place;
        }
        if (here == null) here = onward.firstKey();
        if (!allInReach(onward, here)) return List.of();
        List<String> route = new ArrayList<>(List.of(here));
        while (route.size() <= tickets.length) {
            TreeMap<String, Integer> ends = onward.get(here);
            for (String end : List.copyOf(ends.keySet())) {
                ends.merge(end, -1, (a, b) -> a + b == 0 ? null : a + b);
                if (allInReach(onward, end)) {
                    here = end;
                    break;
                }
                ends.merge(end, 1, Integer::sum);
            }
            route.add(here);
        }
        return route;
    }

    static boolean allInReach(Map<String, TreeMap<String, Integer>> onward, String from) {
        Set<String> seen = new HashSet<>(List.of(from));
        Deque<String> waiting = new ArrayDeque<>(seen);
        while (!waiting.isEmpty()) {
            for (String end : onward.getOrDefault(waiting.pop(), new TreeMap<>()).keySet()) if (seen.add(end)) waiting.push(end);
        }
        for (String place : onward.keySet()) if (!onward.get(place).isEmpty() && !seen.contains(place)) return false;
        return true;
    }
}
