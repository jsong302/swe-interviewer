#include "status.h"

#include <algorithm>

std::string nameOf(State state) {
    switch (state) {
        case State::Waiting: return "waiting";
        case State::Ready: return "ready";
        case State::Running: return "running";
        case State::Done: return "done";
        case State::Failed: return "failed";
    }
    return "";
}

State stateOf(const Job& job) {
    if (job.isRunning) {
        return State::Running;
    }
    if (std::ranges::any_of(job.needs, [](const Job* need) { return stateOf(*need) != State::Done; })) {
        return State::Waiting;
    }
    if (!isValid(job)) {
        return State::Ready;
    }
    return *job.outcome == Outcome::Success ? State::Done : State::Failed;
}

bool isValid(const Job& job) {
    if (!job.outcome || job.askedAt > job.builtAt) {
        return false;
    }
    return std::ranges::all_of(job.needs, [&](const Job* need) { return need->changedAt < job.builtAt; });
}
