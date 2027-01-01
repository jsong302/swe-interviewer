import java.util.List;

/** Hands out the jobs of a night and keeps track of which results still count. */
class JobBoard {
    private final Clock clock = new Clock();
    private final Jobs jobs = new Jobs();
    private final Runs runs = new Runs(clock);
    private final Picker picker = new Picker(jobs);

    boolean add(String name, List<String> needs) {
        return jobs.add(name, needs) != null;
    }

    /** Returns null if no job may start. */
    String next() {
        Job job = picker.choose();
        if (job == null) {
            return null;
        }
        return runs.start(job).number() + " " + job.name;
    }

    boolean done(int run) {
        return runs.end(run, Job.Outcome.SUCCESS, "run " + run) != null;
    }

    boolean doneWith(int run, String digest) {
        return runs.end(run, Job.Outcome.SUCCESS, digest) != null;
    }

    boolean failed(int run) {
        return runs.end(run, Job.Outcome.FAILURE, null) != null;
    }

    boolean rerun(String name) {
        Job job = jobs.find(name);
        if (job == null) {
            return false;
        }
        job.askedAt = clock.tick();
        return true;
    }

    /** Returns null for an unknown name. */
    String state(String name) {
        Job job = jobs.find(name);
        return job == null ? null : Status.of(job).toString();
    }

    /** How many jobs are waiting, ready, running, done and failed. */
    int[] counts() {
        int[] counts = new int[State.values().length];
        for (Job job : jobs.all()) {
            counts[Status.of(job).ordinal()]++;
        }
        return counts;
    }

    List<String> failures() {
        return jobs.all().stream().filter(job -> Status.of(job) == State.FAILED).map(job -> job.name).toList();
    }
}
