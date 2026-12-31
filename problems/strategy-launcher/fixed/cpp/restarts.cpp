#include "restarts.h"

#include <algorithm>

void Restarts::crashed(Strategy& strategy, long long now) const {
    if (strategy.readyAt && now - *strategy.readyAt >= stableAfter_) {
        strategy.crashes = 0;
    }
    ++strategy.crashes;
    if (strategy.crashes >= maxCrashes_) {
        strategy.state = State::Failed;
    } else {
        strategy.state = State::Waiting;
        strategy.retryAt = now + delayAfter(strategy.crashes);
    }
}

void Restarts::forgive(Strategy& strategy) const {
    strategy.crashes = 0;
    strategy.retryAt = 0;
    strategy.state = State::Waiting;
}

long long Restarts::delayAfter(int crashes) const {
    long long delay = baseDelay_;
    for (int i = 1; i < crashes && delay < maxDelay_; ++i) {
        delay *= 2;
    }
    return std::min(delay, maxDelay_);
}
