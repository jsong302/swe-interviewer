#pragma once

#include <set>
#include <vector>

#include "alert.h"
#include "condition.h"

struct ByNumber {
    template <class T>
    bool operator()(const T* a, const T* b) const {
        return a->number < b->number;
    }
};

/// Updates these conditions and all that depend on them. Returns the alerts that fire.
///
/// A condition uses only earlier ones. Taken in the order added, each is worked out once, after all its parts.
std::vector<Alert*> carryOn(const std::vector<Condition*>& start);
