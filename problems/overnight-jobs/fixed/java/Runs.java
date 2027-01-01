import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Numbers the runs and keeps those that have not ended. */
class Runs {
    record Run(int number, Job job, long startedAt, List<String> inputs) {}

    private final Clock clock;
    private final Map<Integer, Run> going = new HashMap<>();
    private int started;

    Runs(Clock clock) {
        this.clock = clock;
    }

    Run start(Job job) {
        Run run = new Run(++started, job, clock.tick(), job.outputsNeeded());
        going.put(run.number(), run);
        job.isRunning = true;
        return run;
    }

    /**
     * Returns the job, or null if no such run is going on. The output is only used after a success. A run that failed
     * has left the old one in place.
     */
    Job end(int number, Job.Outcome outcome, String output) {
        Run run = going.remove(number);
        if (run == null) {
            return null;
        }
        Job job = run.job();
        job.isRunning = false;
        job.outcome = outcome;
        job.startedAt = run.startedAt();
        job.inputs = run.inputs();
        if (outcome == Job.Outcome.SUCCESS) {
            job.output = output;
        }
        return job;
    }
}
