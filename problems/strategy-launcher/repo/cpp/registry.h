#pragma once

#include <deque>
#include <string>
#include <unordered_map>
#include <vector>

#include "strategy.h"

/// Owns all strategies, in the order they were added. A need must be added before what relies on it.
class Registry {
public:
    /// Returns the new strategy, or null if the name is taken or a need is unknown.
    Strategy* add(const std::string& name, const std::vector<std::string>& needs);

    /// Null for an unknown name.
    Strategy* find(const std::string& name) const;

    std::deque<Strategy>& all() { return strategies_; }

    /// The strategies that name this one among their needs.
    std::vector<Strategy*> dependentsOf(const Strategy& strategy);

private:
    std::deque<Strategy> strategies_;  // a deque never moves them, so pointers stay valid
    std::unordered_map<std::string, Strategy*> byName_;
};
