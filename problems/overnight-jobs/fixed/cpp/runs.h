#pragma once

#include <unordered_map>
#include <vector>

#include "clock.h"
#include "job.h"

/// Numbers the runs and keeps those that have not ended.
class Runs {
public:
    explicit Runs(Clock& clock) : clock_(clock) {}

    /// Returns the number of the new run.
    int start(Job& job);

    /// Returns the job, or null if no such run is going on. The output is only used after a success. A run that failed
    /// has left the old one in place.
    Job* end(int number, Outcome outcome, const Output& output);

private:
    struct Run {
        Job* job;
        long long startedAt;
        std::vector<Output> inputs;
    };

    Clock& clock_;
    std::unordered_map<int, Run> going_;
    int started_ = 0;
};
