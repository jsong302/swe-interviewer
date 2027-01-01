#pragma once

#include <vector>

#include "condition.h"

/// Several conditions together. One part with the decisive value is enough to settle it.
class Group : public Form {
public:
    Group(const std::vector<Condition*>& parts, Truth decisive) : decisive_(decisive), parts_(parts) {}

    Truth value() const override;
    void attach(Condition& owner) override;
    void detach(Condition& owner) override;

private:
    Truth decisive_;
    std::vector<Condition*> parts_;
};
