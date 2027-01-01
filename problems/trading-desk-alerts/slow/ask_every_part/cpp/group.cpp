#include "group.h"

Truth Group::value() const {
    bool unknown = false;
    for (const Condition* part : parts_) {
        if (part->value() == decisive_) {
            return decisive_;
        }
        unknown = unknown || part->value() == Truth::Unknown;
    }
    return unknown ? Truth::Unknown : oppositeOf(decisive_);
}

void Group::attach(Condition& owner) {
    for (Condition* part : parts_) {
        part->usedBy[&owner] = 1;
    }
}

void Group::detach(Condition& owner) {
    for (Condition* part : parts_) {
        part->usedBy.erase(&owner);
    }
}
