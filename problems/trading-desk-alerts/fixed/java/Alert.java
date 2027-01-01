/** Fires when one condition comes true, and again only after another one has armed it. */
class Alert {
    final String name;
    /** In the order added. */
    final int number;
    private final Condition when;
    private final Condition again;
    private boolean armed;

    Alert(String name, int number, Condition when, Condition again) {
        this.name = name;
        this.number = number;
        this.when = when;
        this.again = again;
        armed = when.value() != Condition.Truth.TRUE;
        when.alerts.add(this);
        again.alerts.add(this);
    }

    boolean isArmed() {
        return armed;
    }

    /** Brings the alert up to date, and returns whether it fires now. */
    boolean look() {
        if (when.value() == Condition.Truth.TRUE) {
            boolean fires = armed;
            armed = false;
            return fires;
        }
        if (again.value() == Condition.Truth.TRUE) {
            armed = true;
        }
        return false;
    }
}
