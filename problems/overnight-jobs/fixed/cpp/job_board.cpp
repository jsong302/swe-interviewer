#include "job_board.h"

bool JobBoard::add(const std::string& name, const std::vector<std::string>& needs) {
    Job* job = jobs_.add(name, needs);
    if (job == nullptr) {
        return false;
    }
    status_.add(*job);
    return true;
}

std::optional<std::string> JobBoard::next() {
    Job* job = picker_.choose();
    if (job == nullptr) {
        return std::nullopt;
    }
    const int run = runs_.start(*job);
    status_.refresh(*job);
    return std::to_string(run) + " " + job->name;
}

bool JobBoard::done(int run) {
    return end(run, Outcome::Success, "run " + std::to_string(run));  // no digest has a space
}

bool JobBoard::doneWith(int run, const std::string& digest) { return end(run, Outcome::Success, digest); }

bool JobBoard::failed(int run) { return end(run, Outcome::Failure, std::nullopt); }

bool JobBoard::rerun(const std::string& name) {
    Job* job = jobs_.find(name);
    if (job == nullptr) {
        return false;
    }
    job->askedAt = clock_.tick();
    status_.refresh(*job);
    return true;
}

std::optional<std::string> JobBoard::state(const std::string& name) const {
    const Job* job = jobs_.find(name);
    return job == nullptr ? std::nullopt : std::optional(nameOf(job->state));
}

std::array<int, kStates> JobBoard::counts() const {
    std::array<int, kStates> counts{};
    for (int i = 0; i < kStates; ++i) {
        counts[i] = static_cast<int>(status_.in(static_cast<State>(i)).size());
    }
    return counts;
}

std::vector<std::string> JobBoard::failures() const {
    std::vector<std::string> names;
    for (const Job* job : status_.in(State::Failed)) {
        names.push_back(job->name);
    }
    return names;
}

bool JobBoard::end(int run, Outcome outcome, const Output& output) {
    Job* job = runs_.end(run, outcome, output);
    if (job == nullptr) {
        return false;
    }
    status_.refresh(*job);
    return true;
}
