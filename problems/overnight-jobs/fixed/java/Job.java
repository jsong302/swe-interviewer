import java.util.ArrayList;
import java.util.List;

/** One job and what is known about its last result. Times come from the clock. */
class Job {
    /** How a run ended. */
    enum Outcome {
        SUCCESS,
        FAILURE
    }

    final String name;
    final int order;
    final List<Job> needs;
    final List<Job> dependents = new ArrayList<>();

    /** Kept right by {@link Status}. */
    State state = State.WAITING;

    boolean isRunning;
    /** Of the last run that has ended, or null if none has. */
    Outcome outcome;
    /** When that run started. */
    long startedAt;
    /** The outputs of the needs at that moment, with null for one that had none. */
    List<String> inputs = List.of();
    /** Of the last run that succeeded, or null if none has. */
    String output;
    /** When somebody last asked for another run. */
    long askedAt;

    Job(String name, int order, List<Job> needs) {
        this.name = name;
        this.order = order;
        this.needs = needs;
    }

    List<String> outputsNeeded() {
        List<String> outputs = new ArrayList<>(needs.size());
        for (Job need : needs) {
            outputs.add(need.output);
        }
        return outputs;
    }
}
