#pragma once

#include <string>
#include <vector>

#include "journal.h"
#include "registry.h"
#include "slots.h"

/// Chooses what to start.
class Planner {
public:
    /// Nothing to do: every tick looks at everything.
    void offer(Strategy&) {}

    Planner(Registry& registry, Slots& slots, Journal& journal)
        : registry_(registry), slots_(slots), journal_(journal) {}

    std::vector<std::string> startDue(long long now) {
        std::vector<std::string> started;
        for (Strategy& strategy : registry_.all()) {
            if (!slots_.hasFree()) {
                break;
            }
            if (strategy.canStart(now)) {
                slots_.take();
                strategy.start();
                journal_.started(strategy, now);
                started.push_back(strategy.name);
            }
        }
        return started;
    }

private:
    Registry& registry_;
    Slots& slots_;
    Journal& journal_;
};
