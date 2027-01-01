#include "status.h"

#include <algorithm>
#include <iterator>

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

namespace {

/// Whether the last result still counts, given what has happened since.
bool isValid(const Job& job) {
    return job.outcome && job.askedAt <= job.startedAt &&
           std::ranges::equal(job.inputs, job.needs, {}, {}, &Job::output);
}

/// The state that follows from the job itself and the states of its needs.
State stateOf(const Job& job) {
    if (job.isRunning) {
        return State::Running;
    }
    if (std::ranges::any_of(job.needs, [](const Job* need) { return need->state != State::Done; })) {
        return State::Waiting;
    }
    if (!isValid(job)) {
        return State::Ready;
    }
    return *job.outcome == Outcome::Success ? State::Done : State::Failed;
}

}  // namespace

void Status::add(Job& job) {
    jobs_.push_back(&job);
    refresh(job);
}

std::vector<Job*> Status::in(State state) const {
    std::vector<Job*> found;
    std::ranges::copy_if(jobs_, std::back_inserter(found), [&](const Job* job) { return job->state == state; });
    return found;
}

Job* Status::firstReady() const {
    const auto found = std::ranges::find(jobs_, State::Ready, &Job::state);
    return found == jobs_.end() ? nullptr : *found;
}

void Status::refresh(Job& changed) {
    // A job's output changes only when a run ends, and a running job is not done. So other jobs notice a new output
    // when the job becomes done. They are visited in the order added, and so each one after all that it needs.
    JobSet due{&changed};
    while (!due.empty()) {
        Job& job = **due.begin();
        due.erase(due.begin());
        const State before = job.state;
        const State after = stateOf(job);
        if (before == after) {
            continue;
        }
        job.state = after;
        if (before == State::Done || after == State::Done) {
            due.insert(job.dependents.begin(), job.dependents.end());
        }
    }
}
