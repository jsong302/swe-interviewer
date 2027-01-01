#pragma once

#include "form.h"
#include "ladder.h"

/// Compares a number of the market with a limit.
class Level : public Form {
public:
    Level(Ladder& ladder, bool above, long long limit) : ladder_(ladder), above_(above), step_(above ? limit + 1 : limit) {}

    Truth value() const override {
        const auto number = ladder_.number();
        return number ? truthOf((*number >= step_) == above_) : Truth::Unknown;
    }

    void attach(Condition& owner) override { ladder_.add(step_, owner); }
    void detach(Condition& owner) override { ladder_.remove(step_, owner); }

private:
    Ladder& ladder_;
    bool above_;
    long long step_;
};
