#pragma once

#include <array>
#include <set>
#include <string>

#include "job.h"

inline constexpr int kStates = 5;

std::string nameOf(State state);

/// Keeps the state of every job up to date.
class Status {
public:
    struct AddedFirst {
        bool operator()(const Job* a, const Job* b) const { return a->order < b->order; }
    };
    using JobSet = std::set<Job*, AddedFirst>;

    void add(Job& job);

    /// Call this after any change to a job. It follows the change to every job behind it that is affected.
    void refresh(Job& changed);

    /// All jobs in a state, in the order added.
    const JobSet& in(State state) const { return byState_[static_cast<int>(state)]; }

private:
    std::array<JobSet, kStates> byState_;
};
