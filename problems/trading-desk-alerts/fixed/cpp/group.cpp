#include "group.h"

#include <utility>

Group::Group(std::vector<Condition*> parts, Truth decisive) : decisive_(decisive), parts_(std::move(parts)) {
    for (const Condition* part : parts_) {
        ++count(part->value());
    }
}

Truth Group::value() const {
    if (has(decisive_)) {
        return decisive_;
    }
    return has(Truth::Unknown) ? Truth::Unknown : oppositeOf(decisive_);
}

void Group::attach(Condition& owner) {
    for (Condition* part : parts_) {
        ++part->usedBy[&owner];
    }
}

void Group::detach(Condition& owner) {
    for (Condition* part : parts_) {
        part->usedBy.erase(&owner);
    }
}

void Group::partChanged(Truth before, Truth now, int times) {
    count(before) -= times;
    count(now) += times;
}
