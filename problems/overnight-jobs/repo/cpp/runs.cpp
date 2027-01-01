#include "runs.h"

int Runs::start(Job& job) {
    ++started_;
    going_[started_] = {&job};
    job.isRunning = true;
    return started_;
}

bool Runs::end(int number, Outcome outcome) {
    const auto found = going_.find(number);
    if (found == going_.end()) {
        return false;
    }
    Job& job = *found->second.job;
    going_.erase(found);
    job.isRunning = false;
    job.outcome = outcome;
    job.builtAt = clock_.tick();
    if (outcome == Outcome::Success) {
        job.changedAt = job.builtAt;
    }
    return true;
}
