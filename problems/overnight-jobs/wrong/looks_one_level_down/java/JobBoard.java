import java.util.Arrays;
import java.util.List;

/** Hands out the jobs of a night and keeps track of which results still count. */
class JobBoard {
    private final Clock clock = new Clock();
    private final Jobs jobs = new Jobs();
    private final Runs runs = new Runs(clock);
    private final Status status = new Status();
    private final Picker picker = new Picker(jobs.all());

    boolean add(String name, List<String> needs) {
        Job job = jobs.add(name, needs);
        if (job == null) {
            return false;
        }
        status.add(job);
        return true;
    }

    /** Returns null if no job may start. */
    String next() {
        Job job = picker.choose();
        if (job == null) {
            return null;
        }
        Runs.Run run = runs.start(job);
        status.refresh(job);
        return run.number() + " " + job.name;
    }

    boolean done(int run) {
        return end(run, Job.Outcome.SUCCESS, "run " + run); // no digest has a space
    }

    boolean doneWith(int run, String digest) {
        return end(run, Job.Outcome.SUCCESS, digest);
    }

    boolean failed(int run) {
        return end(run, Job.Outcome.FAILURE, null);
    }

    boolean rerun(String name) {
        Job job = jobs.find(name);
        if (job == null) {
            return false;
        }
        job.askedAt = clock.tick();
        status.refresh(job);
        return true;
    }

    /** Returns null for an unknown name. */
    String state(String name) {
        Job job = jobs.find(name);
        return job == null ? null : job.state.toString();
    }

    /** How many jobs are waiting, ready, running, done and failed. */
    int[] counts() {
        return Arrays.stream(State.values()).mapToInt(state -> status.in(state).size()).toArray();
    }

    List<String> failures() {
        return status.in(State.FAILED).stream().map(job -> job.name).toList();
    }

    private boolean end(int run, Job.Outcome outcome, String output) {
        Job job = runs.end(run, outcome, output);
        if (job == null) {
            return false;
        }
        status.refresh(job);
        return true;
    }
}
