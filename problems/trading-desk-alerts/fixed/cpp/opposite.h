#pragma once

#include "condition.h"

/// True while another condition is false, and the other way round.
class Opposite : public Form {
public:
    explicit Opposite(Condition& part) : part_(part) {}

    Truth value() const override { return oppositeOf(part_.value()); }

    void attach(Condition& owner) override { part_.usedBy[&owner] = 1; }
    void detach(Condition& owner) override { part_.usedBy.erase(&owner); }

private:
    Condition& part_;
};
