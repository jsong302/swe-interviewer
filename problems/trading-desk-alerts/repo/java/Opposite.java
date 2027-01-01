/** True while another condition is false, and the other way round. */
class Opposite implements Condition {
    private final Condition part;

    Opposite(Condition part) {
        this.part = part;
    }

    @Override
    public Truth value() {
        return part.value().opposite();
    }
}
