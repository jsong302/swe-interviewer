/** Chooses the job for the next free machine. */
class Picker {
    private final Jobs jobs;

    Picker(Jobs jobs) {
        this.jobs = jobs;
    }

    /** Returns null if no job may start. */
    Job choose() {
        return jobs.all().stream().filter(Picker::mayStart).findFirst().orElse(null);
    }

    private static boolean mayStart(Job job) {
        if (job.isRunning || Status.isValid(job)) {
            return false;
        }
        return job.needs.stream().allMatch(need -> need.outcome == Job.Outcome.SUCCESS);
    }
}
