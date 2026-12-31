#pragma once

#include <string>
#include <vector>

#include "journal.h"
#include "registry.h"

/// Stops strategies that have lost something they need.
class Shutdown {
public:
    Shutdown(Registry& registry, Journal& journal) : registry_(registry), journal_(journal) {}

    std::vector<std::string> stopDependents(const Strategy& strategy, long long now);

private:
    /// Everything that is up and relies on the strategy, directly or through others. Latest added first.
    std::vector<Strategy*> upDependents(const Strategy& strategy);

    Registry& registry_;
    Journal& journal_;
};
