import java.util.Collection;
import java.util.Comparator;
import java.util.TreeSet;

/** Carries a change on to everything that depends on it. */
class Changes {
    private Changes() {}

    /**
     * Updates these conditions and all that depend on them. Returns the alerts to look at, in the order added.
     *
     * <p>A condition uses only earlier ones. Taken in the order added, each is worked out once, after all its parts.
     */
    static Collection<Alert> carryOn(Collection<Condition> start) {
        TreeSet<Condition> waiting = new TreeSet<>(Comparator.comparingInt(condition -> condition.number));
        TreeSet<Alert> alerts = new TreeSet<>(Comparator.comparingInt(alert -> alert.number));
        waiting.addAll(start);
        while (!waiting.isEmpty()) {
            Condition condition = waiting.pollFirst();
            Condition.Truth before = condition.value();
            if (condition.update()) {
                alerts.addAll(condition.alerts);
                condition.usedBy.forEach((user, times) -> {
                    user.partChanged(before, condition.value(), times);
                    waiting.add(user);
                });
            }
        }
        return alerts;
    }
}
