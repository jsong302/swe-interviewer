/** Limits how many strategies are starting at once. */
class Slots {
    private final int limit;
    private int taken;

    Slots(int limit) {
        this.limit = limit;
    }

    boolean hasFree() {
        return taken < limit;
    }

    void take() {
        taken++;
    }

    void giveBack() {
        taken--;
    }
}
