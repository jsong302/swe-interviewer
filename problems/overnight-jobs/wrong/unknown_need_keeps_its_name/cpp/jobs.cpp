#include "jobs.h"

#include <utility>

Job* Jobs::add(const std::string& name, const std::vector<std::string>& needs) {
    if (byName_.contains(name)) {
        return nullptr;
    }
    std::vector<Job*> found;
    for (const std::string& need : needs) {
        found.push_back(byName_[need]);
        if (found.back() == nullptr) {
            return nullptr;
        }
    }
    Job& job = jobs_.emplace_back();
    job.name = name;
    job.order = static_cast<int>(jobs_.size()) - 1;
    job.needs = std::move(found);
    for (Job* need : job.needs) {
        need->dependents.push_back(&job);
    }
    byName_[name] = &job;
    return &job;
}

Job* Jobs::find(const std::string& name) const {
    const auto found = byName_.find(name);
    return found == byName_.end() ? nullptr : found->second;
}
