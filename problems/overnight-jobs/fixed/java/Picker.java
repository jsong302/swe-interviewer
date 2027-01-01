/** Chooses the job for the next free machine. */
class Picker {
    private final Status status;

    Picker(Status status) {
        this.status = status;
    }

    /** Returns null if no job may start. */
    Job choose() {
        return status.firstReady();
    }
}
