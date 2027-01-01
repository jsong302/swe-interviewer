/** Chooses the job for the next free machine. */
class Picker {
    private final Jobs jobs;

    Picker(Jobs jobs) {
        this.jobs = jobs;
    }

    /** Returns null if no job may start. */
    Job choose() {
        return jobs.all().stream().filter(job -> Status.of(job) == State.READY).findFirst().orElse(null);
    }
}
