#include "planner.h"

void Planner::offer(Strategy& strategy) {
    if (strategy.mayRun()) {
        delayed_.push({strategy.retryAt, &strategy});
    }
}

std::vector<std::string> Planner::startDue(long long now) {
    while (!delayed_.empty() && delayed_.top().startAt <= now) {
        due_.insert(delayed_.top().strategy);
        delayed_.pop();
    }
    std::vector<std::string> started;
    while (!due_.empty() && slots_.hasFree()) {
        Strategy& strategy = **due_.begin();
        due_.erase(due_.begin());
        if (strategy.canStart(now)) {
            slots_.take();
            strategy.start();
            journal_.started(strategy, now);
            started.push_back(strategy.name);
        }
    }
    return started;
}
