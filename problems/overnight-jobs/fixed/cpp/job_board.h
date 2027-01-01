#pragma once

#include <array>
#include <optional>
#include <string>
#include <vector>

#include "clock.h"
#include "jobs.h"
#include "picker.h"
#include "runs.h"
#include "status.h"

/// Hands out the jobs of a night and keeps track of which results still count.
class JobBoard {
public:
    JobBoard() : runs_(clock_), picker_(status_) {}
    JobBoard(const JobBoard&) = delete;  // its parts refer to each other
    JobBoard& operator=(const JobBoard&) = delete;

    bool add(const std::string& name, const std::vector<std::string>& needs);
    std::optional<std::string> next();
    bool done(int run);
    bool doneWith(int run, const std::string& digest);
    bool failed(int run);
    bool rerun(const std::string& name);
    std::optional<std::string> state(const std::string& name) const;

    /// How many jobs are waiting, ready, running, done and failed.
    std::array<int, kStates> counts() const;
    std::vector<std::string> failures() const;

private:
    bool end(int run, Outcome outcome, const Output& output);

    Clock clock_;
    Jobs jobs_;
    Runs runs_;
    Status status_;
    Picker picker_;
};
