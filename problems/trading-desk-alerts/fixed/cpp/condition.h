#pragma once

#include <memory>
#include <unordered_map>
#include <utility>
#include <vector>

#include "form.h"
#include "truth.h"

class Alert;

/// A condition with its latest value, and everything that depends on it.
class Condition {
public:
    Condition(int number, std::unique_ptr<Form> form) : number(number), form_(std::move(form)), value_(form_->value()) {
        form_->attach(*this);
    }
    Condition(const Condition&) = delete;  // others refer to it
    Condition& operator=(const Condition&) = delete;

    const int number;                             // in the order added
    std::unordered_map<Condition*, int> usedBy;  // and how many times each of them names it
    std::vector<Alert*> alerts;

    Truth value() const { return value_; }

    /// Takes another form. The value is still that of the old one.
    void replace(std::unique_ptr<Form> form) {
        form_->detach(*this);
        form_ = std::move(form);
        form_->attach(*this);
    }

    void partChanged(Truth before, Truth now, int times) { form_->partChanged(before, now, times); }

    /// Works out the value again, and returns whether it is another one.
    bool update() {
        const Truth before = std::exchange(value_, form_->value());
        return before != value_;
    }

private:
    std::unique_ptr<Form> form_;
    Truth value_;
};
