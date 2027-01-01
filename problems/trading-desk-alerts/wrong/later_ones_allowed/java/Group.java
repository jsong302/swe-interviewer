import java.util.List;

/** Several conditions together. One part with the decisive value is enough to settle it. */
class Group implements Form {
    private final Condition.Truth decisive;
    /** As often as the text names each of them. */
    private final List<Condition> parts;
    /** How many of the parts have each value. */
    private final int[] counts = new int[Condition.Truth.values().length];

    Group(List<Condition> parts, Condition.Truth decisive) {
        this.parts = parts;
        this.decisive = decisive;
        for (Condition part : parts) {
            counts[part.value().ordinal()]++;
        }
    }

    @Override
    public Condition.Truth value() {
        if (has(decisive)) {
            return decisive;
        }
        return has(Condition.Truth.UNKNOWN) ? Condition.Truth.UNKNOWN : decisive.opposite();
    }

    @Override
    public java.util.Collection<Condition> parts() {
        return parts;
    }

    private boolean has(Condition.Truth value) {
        return counts[value.ordinal()] > 0;
    }

    @Override
    public void attach(Condition owner) {
        parts.forEach(part -> part.usedBy.merge(owner, 1, Integer::sum));
    }

    @Override
    public void detach(Condition owner) {
        parts.forEach(part -> part.usedBy.remove(owner));
    }

    @Override
    public void partChanged(Condition.Truth before, Condition.Truth now, int times) {
        counts[before.ordinal()] -= times;
        counts[now.ordinal()] += times;
    }
}
