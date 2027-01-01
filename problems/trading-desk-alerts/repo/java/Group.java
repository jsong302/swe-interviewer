import java.util.List;

/** `all` and `any`, which differ in their decisive value. */
class Group implements Condition {
    private final List<Condition> parts;
    private final Truth decisive;

    Group(List<Condition> parts, Truth decisive) {
        this.parts = parts;
        this.decisive = decisive;
    }

    @Override
    public Truth value() {
        for (Condition part : parts) {
            Truth value = part.value();
            if (value == Truth.UNKNOWN || value == decisive) {
                return value;
            }
        }
        return decisive.opposite();
    }
}
