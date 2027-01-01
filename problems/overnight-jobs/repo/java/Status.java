/** Works out the state of a job. */
class Status {
    private Status() {}

    static State of(Job job) {
        if (job.isRunning) {
            return State.RUNNING;
        }
        if (job.needs.stream().anyMatch(need -> of(need) != State.DONE)) {
            return State.WAITING;
        }
        if (!isValid(job)) {
            return State.READY;
        }
        return job.outcome == Job.Outcome.SUCCESS ? State.DONE : State.FAILED;
    }

    /** Whether the last result still counts, given what has happened since. */
    static boolean isValid(Job job) {
        if (job.outcome == null || job.askedAt > job.builtAt) {
            return false;
        }
        return job.needs.stream().allMatch(need -> need.changedAt < job.builtAt);
    }
}
