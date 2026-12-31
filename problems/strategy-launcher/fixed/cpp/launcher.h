#pragma once

#include <optional>
#include <string>
#include <vector>

#include "journal.h"
#include "planner.h"
#include "registry.h"
#include "restarts.h"
#include "shutdown.h"
#include "slots.h"

/// Starts strategies in a safe order and brings them back when they die.
class Launcher {
public:
    Launcher(int slots, long long baseDelay, long long maxDelay, long long stableAfter, int maxCrashes);
    Launcher(const Launcher&) = delete;  // its parts refer to each other
    Launcher& operator=(const Launcher&) = delete;

    bool add(const std::string& name, const std::vector<std::string>& needs);
    std::vector<std::string> tick(long long now);
    bool ready(const std::string& name, long long now);
    std::vector<std::string> exited(const std::string& name, long long now);
    bool reset(const std::string& name);
    std::vector<std::string> hold(const std::string& name, long long now);
    bool release(const std::string& name);
    std::optional<std::string> state(const std::string& name) const;
    std::vector<std::string> journal(int since) const;

private:
    Registry registry_;
    Journal journal_;
    Slots slots_;
    Restarts restarts_;
    Planner planner_;
    Shutdown shutdown_;
};
