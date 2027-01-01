#include "job_board.h"

bool JobBoard::add(const std::string& name, const std::vector<std::string>& needs) {
    return jobs_.add(name, needs) != nullptr;
}

std::optional<std::string> JobBoard::next() {
    Job* job = picker_.choose();
    if (job == nullptr) {
        return std::nullopt;
    }
    return std::to_string(runs_.start(*job)) + " " + job->name;
}

bool JobBoard::done(int run) { return runs_.end(run, Outcome::Success, "run " + std::to_string(run)) != nullptr; }

bool JobBoard::doneWith(int run, const std::string& digest) {
    return runs_.end(run, Outcome::Success, digest) != nullptr;
}

bool JobBoard::failed(int run) { return runs_.end(run, Outcome::Failure, std::nullopt) != nullptr; }

bool JobBoard::rerun(const std::string& name) {
    Job* job = jobs_.find(name);
    if (job == nullptr) {
        return false;
    }
    job->askedAt = clock_.tick();
    return true;
}

std::optional<std::string> JobBoard::state(const std::string& name) const {
    const Job* job = jobs_.find(name);
    return job == nullptr ? std::nullopt : std::optional(nameOf(stateOf(*job)));
}

std::array<int, kStates> JobBoard::counts() const {
    std::array<int, kStates> counts{};
    for (const Job& job : jobs_.all()) {
        ++counts[static_cast<int>(stateOf(job))];
    }
    return counts;
}

std::vector<std::string> JobBoard::failures() const {
    std::vector<std::string> names;
    for (const Job& job : jobs_.all()) {
        if (stateOf(job) == State::Failed) {
            names.push_back(job.name);
        }
    }
    return names;
}
