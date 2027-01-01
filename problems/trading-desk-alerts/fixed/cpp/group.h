#pragma once

#include <array>
#include <vector>

#include "condition.h"

/// Several conditions together. One part with the decisive value is enough to settle it.
class Group : public Form {
public:
    Group(std::vector<Condition*> parts, Truth decisive);

    Truth value() const override;
    void attach(Condition& owner) override;
    void detach(Condition& owner) override;
    void partChanged(Truth before, Truth now, int times) override;

private:
    int& count(Truth value) { return counts_[static_cast<int>(value)]; }
    bool has(Truth value) const { return counts_[static_cast<int>(value)] > 0; }

    Truth decisive_;
    std::vector<Condition*> parts_;  // as often as the text names each of them
    std::array<int, 3> counts_{};    // of the parts with each value
};
