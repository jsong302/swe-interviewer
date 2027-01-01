#pragma once

#include <deque>
#include <string>
#include <unordered_map>
#include <vector>

#include "job.h"

/// Owns all jobs, in the order they were added. A job is always added after everything it needs.
class Jobs {
public:
    /// Returns the new job, or null if the name is taken or a need is unknown.
    Job* add(const std::string& name, const std::vector<std::string>& needs);

    /// Null for an unknown name.
    Job* find(const std::string& name) const;

    std::deque<Job>& all() { return jobs_; }
    const std::deque<Job>& all() const { return jobs_; }

private:
    std::deque<Job> jobs_;  // a deque never moves them, so pointers stay valid
    std::unordered_map<std::string, Job*> byName_;
};
