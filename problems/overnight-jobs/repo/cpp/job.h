#pragma once

#include <optional>
#include <string>
#include <vector>

/// How a run ended.
enum class Outcome { Success, Failure };

/// One job and what is known about its last result. Times come from the clock.
struct Job {
    std::string name;
    std::vector<const Job*> needs;

    bool isRunning = false;
    std::optional<Outcome> outcome;  // of the last run that has ended
    long long builtAt = 0;           // when that result was made
    long long changedAt = 0;         // when the output last changed
    long long askedAt = 0;           // when somebody last asked for another run
};
