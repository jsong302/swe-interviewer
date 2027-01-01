import java.util.List;

/** One job and what is known about its last result. Times come from the clock. */
class Job {
    /** How a run ended. */
    enum Outcome {
        SUCCESS,
        FAILURE
    }

    final String name;
    final List<Job> needs;

    boolean isRunning;
    /** Of the last run that has ended, or null if none has. */
    Outcome outcome;
    /** When that result was made. */
    long builtAt;
    /** When the output last changed. */
    long changedAt;
    /** When somebody last asked for another run. */
    long askedAt;

    Job(String name, List<Job> needs) {
        this.name = name;
        this.needs = needs;
    }
}
