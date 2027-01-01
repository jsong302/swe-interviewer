#pragma once

#include "jobs.h"

/// Chooses the job for the next free machine.
class Picker {
public:
    explicit Picker(Jobs& jobs) : jobs_(jobs) {}

    /// Null if no job may start.
    Job* choose() const;

private:
    Jobs& jobs_;
};
