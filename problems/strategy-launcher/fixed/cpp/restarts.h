#pragma once

#include "strategy.h"

/// Decides when a crashed strategy may start again, and when to give up on it.
class Restarts {
public:
    Restarts(long long baseDelay, long long maxDelay, long long stableAfter, int maxCrashes)
        : baseDelay_(baseDelay), maxDelay_(maxDelay), stableAfter_(stableAfter), maxCrashes_(maxCrashes) {}

    void crashed(Strategy& strategy, long long now) const;
    void forgive(Strategy& strategy) const;

private:
    long long delayAfter(int crashes) const;

    long long baseDelay_;
    long long maxDelay_;
    long long stableAfter_;
    int maxCrashes_;
};
