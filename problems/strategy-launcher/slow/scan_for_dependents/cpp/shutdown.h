#pragma once

#include <string>
#include <vector>

#include "journal.h"
#include "registry.h"
#include "slots.h"
#include "strategy.h"

/// Stops strategies that have lost something they need, or that an operator holds.
class Shutdown {
public:
    Shutdown(Registry& registry, Slots& slots, Journal& journal)
        : registry_(registry), slots_(slots), journal_(journal) {}

    std::vector<std::string> stopDependents(const Strategy& strategy, long long now);
    std::vector<std::string> stopWithDependents(Strategy& strategy, long long now);

private:
    std::vector<Strategy*> upDependents(const Strategy& strategy);
    std::vector<std::string> stopAll(const std::vector<Strategy*>& affected, long long now);

    Registry& registry_;
    Slots& slots_;
    Journal& journal_;
};
