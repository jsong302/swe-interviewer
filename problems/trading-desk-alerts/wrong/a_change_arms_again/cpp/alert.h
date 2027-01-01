#pragma once

#include <string>
#include <utility>

#include "condition.h"

/// Fires when one condition comes true, and again only after another one has armed it.
class Alert {
public:
    Alert(std::string name, int number, Condition& when, Condition& again)
        : name(std::move(name)), number(number), when_(when), again_(again), armed_(when.value() != Truth::True) {
        when.alerts.push_back(this);
        again.alerts.push_back(this);
    }
    Alert(const Alert&) = delete;  // its conditions refer to it
    Alert& operator=(const Alert&) = delete;

    const std::string name;
    const int number;  // in the order added

    void start() { armed_ = when_.value() != Truth::True; }

    bool isArmed() const { return armed_; }

    /// Brings the alert up to date, and returns whether it fires now.
    bool look() {
        if (when_.value() == Truth::True) {
            return std::exchange(armed_, false);
        }
        if (again_.value() == Truth::True) {
            armed_ = true;
        }
        return false;
    }

private:
    const Condition& when_;
    const Condition& again_;
    bool armed_;
};
