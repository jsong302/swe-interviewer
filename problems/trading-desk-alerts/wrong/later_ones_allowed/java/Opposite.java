/** True while another condition is false, and the other way round. */
class Opposite implements Form {
    private final Condition part;

    Opposite(Condition part) {
        this.part = part;
    }

    @Override
    public Condition.Truth value() {
        return part.value().opposite();
    }

    @Override
    public java.util.Collection<Condition> parts() {
        return java.util.List.of(part);
    }

    @Override
    public void attach(Condition owner) {
        part.usedBy.put(owner, 1);
    }

    @Override
    public void detach(Condition owner) {
        part.usedBy.remove(owner);
    }
}
