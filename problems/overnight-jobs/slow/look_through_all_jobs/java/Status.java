import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.List;
import java.util.PriorityQueue;
import java.util.Queue;

/** Keeps the state of every job up to date. */
class Status {
    private static final Comparator<Job> ADDED_FIRST = Comparator.comparingInt(job -> job.order);

    private final List<Job> jobs = new ArrayList<>();

    void add(Job job) {
        jobs.add(job);
        refresh(job);
    }

    /**
     * Call this after any change to a job. It follows the change to every job behind it that is affected.
     *
     * <p>A job's output changes only when a run ends, and a running job is not done. So other jobs notice a new output
     * when the job becomes done. They are visited in the order added, and so each one after all that it needs.
     */
    void refresh(Job changed) {
        Queue<Job> due = new PriorityQueue<>(ADDED_FIRST);
        due.add(changed);
        while (!due.isEmpty()) {
            Job job = due.remove();
            State before = job.state;
            State after = stateOf(job);
            if (before == after) {
                continue;
            }
            job.state = after;
            if (before == State.DONE || after == State.DONE) {
                due.addAll(job.dependents);
            }
        }
    }

    /** All jobs in a state, in the order added. */
    Collection<Job> in(State state) {
        return jobs.stream().filter(job -> job.state == state).toList();
    }

    /** Returns null if no job is ready. */
    Job firstReady() {
        return jobs.stream().filter(job -> job.state == State.READY).findFirst().orElse(null);
    }

    /** The state that follows from the job itself and the states of its needs. */
    private static State stateOf(Job job) {
        if (job.isRunning) {
            return State.RUNNING;
        }
        for (Job need : job.needs) {
            if (need.state != State.DONE) {
                return State.WAITING;
            }
        }
        if (!isValid(job)) {
            return State.READY;
        }
        return job.outcome == Job.Outcome.SUCCESS ? State.DONE : State.FAILED;
    }

    /** Whether the last result still counts, given what has happened since. */
    private static boolean isValid(Job job) {
        return job.outcome != null && job.askedAt <= job.startedAt && job.inputs.equals(job.outputsNeeded());
    }
}
