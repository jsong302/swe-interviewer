import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Objects;
import java.util.Set;
import java.util.TreeMap;

/**
 * One number of the market, and the conditions that compare it with a limit.
 *
 * <p>Each condition has a step: its value differs between the numbers below the step and those from the step on.
 */
class Ladder {
    private final TreeMap<Long, Set<Condition>> steps = new TreeMap<>();
    private Long number;

    Ladder(Long number) {
        this.number = number;
    }

    /** Null if it is not known. */
    Long number() {
        return number;
    }

    void add(long step, Condition condition) {
        steps.computeIfAbsent(step, s -> new LinkedHashSet<>()).add(condition);
    }

    void remove(long step, Condition condition) {
        Set<Condition> there = steps.get(step);
        there.remove(condition);
        if (there.isEmpty()) {
            steps.remove(step);
        }
    }

    /** Returns the conditions whose value is different now. */
    List<Condition> moveTo(Long number) {
        Long before = this.number;
        this.number = number;
        if (Objects.equals(before, number)) {
            return List.of();
        }
        Collection<Set<Condition>> passed = before == null || number == null
                ? steps.values()
                : steps.subMap(Math.min(before, number), false, Math.max(before, number), true).values();
        List<Condition> changed = new ArrayList<>();
        passed.forEach(changed::addAll);
        return changed;
    }
}
