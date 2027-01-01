#pragma once

#include <optional>
#include <string>
#include <vector>

/// How a run ended.
enum class Outcome { Success, Failure };

enum class State { Waiting, Ready, Running, Done, Failed };

/// What a run wrote. None if there is nothing yet.
using Output = std::optional<std::string>;

/// One job and what is known about its last result. Times come from the clock.
struct Job {
    std::string name;
    int order = 0;
    std::vector<Job*> needs;
    std::vector<Job*> dependents;
    State state = State::Waiting;  // kept right by `Status`

    bool isRunning = false;
    std::optional<Outcome> outcome;  // of the last run that has ended
    long long startedAt = 0;         // when that run started
    std::vector<Output> inputs;      // the outputs of the needs at that moment
    Output output;                   // of the last run that succeeded
    long long askedAt = 0;           // when somebody last asked for another run
};
