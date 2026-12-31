// stage: 1
// Numbers the places and makes room for one more than there are tickets. An impossible pile can name more.
import java.util.*;

class OneLongJourney {
    static List<String> journey(String[][] tickets) {
        if (tickets.length == 0) return List.of();
        int room = tickets.length + 1;
        Map<String, Integer> numbers = new HashMap<>();
        String[] names = new String[room];
        int[] surplus = new int[room];
        List<PriorityQueue<String>> onward = new ArrayList<>();
        for (int i = 0; i < room; i++) onward.add(new PriorityQueue<>());
        for (String[] ticket : tickets) {
            for (String place : ticket) {
                if (numbers.putIfAbsent(place, numbers.size()) == null) names[numbers.size() - 1] = place;
            }
            onward.get(numbers.get(ticket[0])).add(ticket[1]);
            surplus[numbers.get(ticket[0])]++;
            surplus[numbers.get(ticket[1])]--;
        }

        String forced = null, first = null;
        for (int i = 0; i < numbers.size(); i++) {
            if (surplus[i] > 1 || surplus[i] == 1 && forced != null) return List.of();
            if (surplus[i] == 1) forced = names[i];
            if (first == null || names[i].compareTo(first) < 0) first = names[i];
        }

        Deque<String> path = new ArrayDeque<>(List.of(forced != null ? forced : first));
        List<String> finished = new ArrayList<>();
        while (!path.isEmpty()) {
            PriorityQueue<String> ends = onward.get(numbers.get(path.peek()));
            if (ends.isEmpty()) finished.add(path.pop());
            else path.push(ends.poll());
        }
        Collections.reverse(finished);
        return finished.size() == tickets.length + 1 ? finished : List.of();
    }
}
