#pragma once

#include <utility>
#include <vector>

#include "condition.h"

/// `all` and `any`, which differ in their decisive value.
class Group : public Condition {
public:
    Group(std::vector<const Condition*> parts, Truth decisive) : parts_(std::move(parts)), decisive_(decisive) {}

    Truth value() const override {
        for (const Condition* part : parts_) {
            const Truth value = part->value();
            if (value == Truth::Unknown || value == decisive_) {
                return value;
            }
        }
        return oppositeOf(decisive_);
    }

private:
    std::vector<const Condition*> parts_;
    Truth decisive_;
};
