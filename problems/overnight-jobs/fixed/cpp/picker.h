#pragma once

#include "status.h"

/// Chooses the job for the next free machine.
class Picker {
public:
    explicit Picker(const Status& status) : status_(status) {}

    /// Null if no job may start.
    Job* choose() const;

private:
    const Status& status_;
};
