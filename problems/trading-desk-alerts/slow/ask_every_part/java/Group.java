import java.util.List;

/** Several conditions together. One part with the decisive value is enough to settle it. */
class Group implements Form {
    private final List<Condition> parts;
    private final Condition.Truth decisive;

    Group(List<Condition> parts, Condition.Truth decisive) {
        this.parts = parts;
        this.decisive = decisive;
    }

    @Override
    public Condition.Truth value() {
        boolean unknown = false;
        for (Condition part : parts) {
            if (part.value() == decisive) {
                return decisive;
            }
            unknown |= part.value() == Condition.Truth.UNKNOWN;
        }
        return unknown ? Condition.Truth.UNKNOWN : decisive.opposite();
    }

    @Override
    public void attach(Condition owner) {
        parts.forEach(part -> part.usedBy.put(owner, 1));
    }

    @Override
    public void detach(Condition owner) {
        parts.forEach(part -> part.usedBy.remove(owner));
    }
}
