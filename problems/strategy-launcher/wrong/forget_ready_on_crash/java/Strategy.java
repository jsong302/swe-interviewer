import java.util.ArrayList;
import java.util.List;

/** One strategy, its state and its counters. */
class Strategy {
    enum State { WAITING, STARTING, RUNNING, FAILED }

    private static final long NEVER = -1;

    final String name;
    final int order;
    final List<Strategy> needs;
    final List<Strategy> dependents = new ArrayList<>();

    private State state = State.WAITING;
    /** Beside the state, not in it, so that a hold cannot lose a failure or a delay. */
    private boolean held;
    private int crashes;
    private long retryAt;
    /** In the current run only. */
    private long readyAt = NEVER;

    Strategy(String name, int order, List<Strategy> needs) {
        this.name = name;
        this.order = order;
        this.needs = List.copyOf(needs);
    }

    State state() {
        return state;
    }

    boolean isUp() {
        return state == State.STARTING || state == State.RUNNING;
    }

    boolean isHeld() {
        return held;
    }

    void setHeld(boolean held) {
        this.held = held;
    }

    long retryAt() {
        return retryAt;
    }

    /** Whether only a delay or a slot can keep this strategy from starting. */
    boolean mayRun() {
        return state == State.WAITING && !held && needs.stream().allMatch(n -> n.state == State.RUNNING);
    }

    boolean canStart(long now) {
        return retryAt <= now && mayRun();
    }

    void start() {
        state = State.STARTING;
    }

    void markReady(long now) {
        state = State.RUNNING;
        readyAt = now;
    }

    void stop() {
        state = State.WAITING;
    }

    /** Whether this run has been ready for at least the given time. */
    boolean wasReadyFor(long duration, long now) {
        return readyAt != NEVER && now - readyAt >= duration;
    }

    /** Counts a crash and returns how many there have been in a row. */
    int countCrash() {
        readyAt = NEVER;
        return ++crashes;
    }

    void forgetCrashes() {
        crashes = 0;
    }

    void retryAt(long time) {
        state = State.WAITING;
        retryAt = time;
    }

    void fail() {
        state = State.FAILED;
    }
}
