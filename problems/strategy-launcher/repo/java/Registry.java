import java.util.ArrayList;
import java.util.Collection;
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

    /** Returns null for an unknown name. */
    Strategy find(String name) {
        return byName.get(name);
    }

    Collection<Strategy> all() {
        return byName.values();
    }

    /** The strategies that name this one among their needs. */
    List<Strategy> dependentsOf(Strategy strategy) {
        List<Strategy> found = new ArrayList<>();
        for (Strategy other : byName.values()) {
            if (other.needs.contains(strategy)) {
                found.add(other);
            }
        }
        return found;
    }
}
