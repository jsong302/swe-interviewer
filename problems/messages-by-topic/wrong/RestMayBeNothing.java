// stage: 1
import java.util.*;

class MessageRouter {
    /** One step of a dotted name. The children are the levels that may follow. */
    private static final class Node {
        final Map<String, Node> children = new TreeMap<>(); // in order, so that topics are found in order
        final Set<String> programs = new HashSet<>();       // those that subscribed to the pattern that ends here
        String last;                                        // last message of the topic that ends here

        /** The node where a dotted name ends, made if it is not there yet. */
        Node make(String name) {
            Node node = this;
            for (String level : levels(name)) node = node.children.computeIfAbsent(level, l -> new Node());
            return node;
        }
    }

    private final Node patterns = new Node(); // "*" and ">" are stored like any other level
    private final Node topics = new Node();

    void subscribe(String program, String pattern) {
        patterns.make(pattern).programs.add(program);
    }

    boolean unsubscribe(String program, String pattern) {
        return remove(patterns, levels(pattern), 0, program);
    }

    List<String> publish(String topic, String message) {
        topics.make(topic).last = message;
        Set<String> found = new TreeSet<>();
        collectPrograms(patterns, levels(topic), 0, found);
        return List.copyOf(found);
    }

    List<List<String>> subscribeWithLast(String program, String pattern) {
        subscribe(program, pattern);
        List<List<String>> found = new ArrayList<>();
        collectTopics(topics, levels(pattern), 0, "", found);
        return found;
    }

    private static String[] levels(String name) {
        return name.split("\\.");
    }

    private static boolean remove(Node node, String[] pattern, int depth, String program) {
        if (depth == pattern.length) return node.programs.remove(program);
        Node child = node.children.get(pattern[depth]);
        if (child == null || !remove(child, pattern, depth + 1, program)) return false;
        if (child.children.isEmpty() && child.programs.isEmpty()) node.children.remove(pattern[depth]);
        return true;
    }

    private static void collectPrograms(Node node, String[] topic, int depth, Set<String> found) {
        if (depth == topic.length) {
            found.addAll(node.programs);
            if (node.children.containsKey(">")) found.addAll(node.children.get(">").programs);
            return;
        }
        Node rest = node.children.get(">");
        if (rest != null) found.addAll(rest.programs);
        for (String level : List.of(topic[depth], "*")) {
            Node child = node.children.get(level);
            if (child != null) collectPrograms(child, topic, depth + 1, found);
        }
    }

    /** `name` is the topic of this node. */
    private static void collectTopics(Node node, String[] pattern, int depth, String name, List<List<String>> found) {
        if (depth == pattern.length) {
            if (node.last != null) found.add(List.of(name, node.last));
            return;
        }
        String level = pattern[depth];
        String start = depth == 0 ? "" : name + ".";
        if (level.equals(">")) {
            node.children.forEach((key, child) -> collectAll(child, start + key, found));
        } else if (level.equals("*")) {
            node.children.forEach((key, child) -> collectTopics(child, pattern, depth + 1, start + key, found));
        } else if (node.children.containsKey(level)) {
            collectTopics(node.children.get(level), pattern, depth + 1, start + level, found);
        }
    }

    private static void collectAll(Node node, String name, List<List<String>> found) {
        if (node.last != null) found.add(List.of(name, node.last));
        node.children.forEach((key, child) -> collectAll(child, name + "." + key, found));
    }
}
