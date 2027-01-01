#include "runs.h"

#include <utility>

int Runs::start(Job& job) {
    Run run{&job, clock_.tick(), {}};
    for (const Job* need : job.needs) {
        run.inputs.push_back(need->output);
    }
    going_.emplace(++started_, std::move(run));
    job.isRunning = true;
    return started_;
}

Job* Runs::end(int number, Outcome outcome, const Output& output) {
    const auto found = going_.find(number);
    if (found == going_.end()) {
        return nullptr;
    }
    Run run = std::move(found->second);
    going_.erase(found);
    Job& job = *run.job;
    job.isRunning = false;
    job.outcome = outcome;
    job.startedAt = run.startedAt;
    job.inputs.clear();
    for (const Job* need : job.needs) {
        job.inputs.push_back(need->output);
    }
    if (outcome == Outcome::Success) {
        job.output = output;
    }
    return &job;
}
