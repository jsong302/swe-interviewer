#pragma once

#include <algorithm>
#include <optional>
#include <string>
#include <utility>
#include <vector>

enum class State { Waiting, Starting, Running, Failed };

/// One strategy, its state and its counters.
class Strategy {
public:
    Strategy(std::string name, int order, std::vector<Strategy*> needs)
        : name(std::move(name)), order(order), needs(std::move(needs)) {}

    const std::string name;
    const int order;
    const std::vector<Strategy*> needs;
    std::vector<Strategy*> dependents;

    State state = State::Waiting;
    bool held = false;  // beside the state, not in it, so that a hold cannot lose a failure or a delay
    int crashes = 0;
    long long retryAt = 0;
    std::optional<long long> readyAt;  // in the current run only

    bool isUp() const { return state == State::Starting || state == State::Running; }

    /// Whether only a delay or a slot can keep this strategy from starting.
    bool mayRun() const {
        return state == State::Waiting && !held &&
               std::ranges::all_of(needs, [](const Strategy* need) { return need->state == State::Running; });
    }

    bool canStart(long long now) const { return retryAt <= now && mayRun(); }

    void start() {
        state = State::Starting;
        readyAt.reset();
    }

    void markReady(long long now) {
        state = State::Running;
        readyAt = now;
    }

    void stop() { state = State::Waiting; }
};
