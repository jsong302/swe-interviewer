#pragma once

#include <string>
#include <vector>

#include "journal.h"
#include "slots.h"
#include "strategy.h"

/// Stops strategies that have lost something they need, or that an operator holds.
class Shutdown {
public:
    Shutdown(Slots& slots, Journal& journal) : slots_(slots), journal_(journal) {}

    std::vector<std::string> stopDependents(const Strategy& strategy, long long now);
    std::vector<std::string> stopWithDependents(Strategy& strategy, long long now);

private:
    std::vector<std::string> stopAll(const std::vector<Strategy*>& affected, long long now);

    Slots& slots_;
    Journal& journal_;
};
