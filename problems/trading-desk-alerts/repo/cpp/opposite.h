#pragma once

#include "condition.h"

/// True while another condition is false, and the other way round.
class Opposite : public Condition {
public:
    explicit Opposite(const Condition& part) : part_(part) {}

    Truth value() const override { return oppositeOf(part_.value()); }

private:
    const Condition& part_;
};
