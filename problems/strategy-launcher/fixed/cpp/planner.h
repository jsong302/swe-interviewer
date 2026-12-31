#pragma once

#include <functional>
#include <queue>
#include <set>
#include <string>
#include <vector>

#include "journal.h"
#include "slots.h"
#include "strategy.h"

/// Chooses what to start.
///
/// A strategy is offered each time the last thing but a delay or a slot stops blocking it. It moves from `delayed_`
/// to `due_` when its delay is over. An offer can go stale while it waits, so it is checked again before the start.
class Planner {
public:
    Planner(Slots& slots, Journal& journal) : slots_(slots), journal_(journal) {}

    void offer(Strategy& strategy);
    std::vector<std::string> startDue(long long now);

private:
    struct AddedFirst {
        bool operator()(const Strategy* a, const Strategy* b) const { return a->order < b->order; }
    };
    struct Offer {
        long long startAt;
        Strategy* strategy;
        bool operator>(const Offer& other) const { return startAt > other.startAt; }
    };

    std::priority_queue<Offer, std::vector<Offer>, std::greater<>> delayed_;
    std::set<Strategy*, AddedFirst> due_;
    Slots& slots_;
    Journal& journal_;
};
