#pragma once

#include "truth.h"

class Condition;

/// What a condition says. It can be replaced while others keep using the condition.
class Form {
public:
    virtual ~Form() = default;
    virtual Truth value() const = 0;

    /// From now on the owner hears about changes.
    virtual void attach(Condition& owner) = 0;
    virtual void detach(Condition& owner) = 0;

    /// A condition that this one names so many times has another value.
    virtual void partChanged(Truth /*before*/, Truth /*now*/, int /*times*/) {}
};
