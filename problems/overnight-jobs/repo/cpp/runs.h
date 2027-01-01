#pragma once

#include <unordered_map>

#include "clock.h"
#include "job.h"

/// Numbers the runs and keeps those that have not ended.
class Runs {
public:
    explicit Runs(Clock& clock) : clock_(clock) {}

    /// Returns the number of the new run.
    int start(Job& job);

    /// Returns false if no such run is going on.
    bool end(int number, Outcome outcome);

private:
    struct Run {
        Job* job;
    };

    Clock& clock_;
    std::unordered_map<int, Run> going_;
    int started_ = 0;
};
