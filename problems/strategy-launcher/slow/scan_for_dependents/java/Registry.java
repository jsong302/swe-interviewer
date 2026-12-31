import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** All strategies, in the order they were added. A need must be added before what relies on it. */
class Registry {
    private final Map<String, Strategy> byName = new LinkedHashMap<>();

    /** Returns the new strategy, or null if the name is taken or a need is unknown. */
    Strategy add(String name, List<String> needs) {
        if (byName.containsKey(name) || !byName.keySet().containsAll(needs)) {
            return null;
        }
        Strategy strategy = new Strategy(name, byName.size(), needs.stream().map(byName::get).toList());
        byName.put(name, strategy);
        return strategy;
    }

    List<Strategy> dependentsOf(Strategy strategy) {
        return byName.values().stream().filter(other -> other.needs.contains(strategy)).toList();
    }

    /** Returns null for an unknown name. */
    Strategy find(String name) {
        return byName.get(name);
    }
}
