import java.util.Collection;

/** Chooses the job for the next free machine. */
class Picker {
    private final Collection<Job> jobs;

    Picker(Collection<Job> jobs) {
        this.jobs = jobs;
    }

    /** Returns null if no job may start. */
    Job choose() {
        return jobs.stream().filter(Picker::mayStart).findFirst().orElse(null);
    }

    private static boolean mayStart(Job job) {
        return !job.isRunning && !Status.isValid(job) && job.needs.stream().allMatch(Picker::isFinished);
    }

    private static boolean isFinished(Job need) {
        return !need.isRunning && need.outcome == Job.Outcome.SUCCESS && Status.isValid(need);
    }
}
