/** Decides when a crashed strategy may start again, and when to give up on it. */
class Restarts {
    private final long baseDelay;
    private final long maxDelay;
    private final long stableAfter;
    private final int maxCrashes;

    Restarts(long baseDelay, long maxDelay, long stableAfter, int maxCrashes) {
        this.baseDelay = baseDelay;
        this.maxDelay = maxDelay;
        this.stableAfter = stableAfter;
        this.maxCrashes = maxCrashes;
    }

    void crashed(Strategy strategy, long now) {
        if (strategy.wasReadyFor(stableAfter, now)) {
            strategy.forgetCrashes();
        }
        int inARow = strategy.countCrash();
        if (inARow >= maxCrashes) {
            strategy.fail();
        } else {
            strategy.retryAt(now + delayAfter(inARow));
        }
    }

    void forgive(Strategy strategy) {
        strategy.forgetCrashes();
        strategy.retryAt(0);
    }

    private long delayAfter(int crashes) {
        long delay = baseDelay;
        for (int i = 1; i < crashes && delay < maxDelay; i++) {
            delay *= 2;
        }
        return Math.min(delay, maxDelay);
    }
}
