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
    Strategy(std::string name, int order, std::vector<const Strategy*> needs)
        : name(std::move(name)), order(order), needs(std::move(needs)) {}

    const std::string name;
    const int order;
    const std::vector<const Strategy*> needs;

    State state = State::Waiting;
    int crashes = 0;
    long long retryAt = 0;
    std::optional<long long> readyAt;

    bool isUp() const { return state == State::Starting || state == State::Running; }

    bool canStart(long long now) const {
        return state == State::Waiting && retryAt <= now &&
               std::ranges::all_of(needs, [](const Strategy* need) { return need->state == State::Running; });
    }

    void start() { state = State::Starting; }

    void markReady(long long now) {
        state = State::Running;
        readyAt = now;
    }

    void stop() { state = State::Waiting; }
};
