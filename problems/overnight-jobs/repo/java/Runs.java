import java.util.HashMap;
import java.util.Map;

/** Numbers the runs and keeps those that have not ended. */
class Runs {
    record Run(int number, Job job) {}

    private final Clock clock;
    private final Map<Integer, Run> going = new HashMap<>();
    private int started;

    Runs(Clock clock) {
        this.clock = clock;
    }

    Run start(Job job) {
        Run run = new Run(++started, job);
        going.put(run.number(), run);
        job.isRunning = true;
        return run;
    }

    /** Returns false if no such run is going on. */
    boolean end(int number, Job.Outcome outcome) {
        Run run = going.remove(number);
        if (run == null) {
            return false;
        }
        Job job = run.job();
        job.isRunning = false;
        job.outcome = outcome;
        job.builtAt = clock.tick();
        if (outcome == Job.Outcome.SUCCESS) {
            job.changedAt = job.builtAt;
        }
        return true;
    }
}
