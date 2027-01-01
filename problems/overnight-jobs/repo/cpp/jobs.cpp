#include "jobs.h"

#include <utility>

Job* Jobs::add(const std::string& name, const std::vector<std::string>& needs) {
    if (byName_.contains(name)) {
        return nullptr;
    }
    std::vector<const Job*> found;
    for (const std::string& need : needs) {
        found.push_back(find(need));
        if (found.back() == nullptr) {
            return nullptr;
        }
    }
    Job& job = jobs_.emplace_back();
    job.name = name;
    job.needs = std::move(found);
    byName_[name] = &job;
    return &job;
}

Job* Jobs::find(const std::string& name) const {
    const auto found = byName_.find(name);
    return found == byName_.end() ? nullptr : found->second;
}
