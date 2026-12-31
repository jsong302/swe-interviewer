// stage: 2
import java.util.*;

class MessageRouter {
    private record Subscription(String program, List<String> pattern) {}

    private final Set<Subscription> subscriptions = new LinkedHashSet<>();

    void subscribe(String program, String pattern) {
        subscriptions.add(new Subscription(program, levels(pattern)));
    }

    boolean unsubscribe(String program, String pattern) {
        return subscriptions.remove(new Subscription(program, levels(pattern)));
    }

    List<String> publish(String topic, String message) {
        List<String> levels = levels(topic);
        Set<String> found = new TreeSet<>();
        for (Subscription s : subscriptions) {
            if (fits(s.pattern, levels)) found.add(s.program);
        }
        return List.copyOf(found);
    }

    private static List<String> levels(String name) {
        return List.of(name.split("\\."));
    }

    private static boolean fits(List<String> pattern, List<String> topic) {
        for (int i = 0; i < pattern.size(); i++) {
            String want = pattern.get(i);
            if (i == topic.size()) return false;
            if (want.equals(">")) return true;
            if (!want.equals("*") && !want.equals(topic.get(i))) return false;
        }
        return pattern.size() == topic.size();
    }
}
