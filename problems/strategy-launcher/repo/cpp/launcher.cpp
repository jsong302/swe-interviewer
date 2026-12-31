#include "launcher.h"

namespace {

std::string nameOf(State state) {
    switch (state) {
        case State::Waiting: return "waiting";
        case State::Starting: return "starting";
        case State::Running: return "running";
        case State::Failed: return "failed";
    }
    return "";
}

}  // namespace

Launcher::Launcher(int slots, long long baseDelay, long long maxDelay, long long stableAfter, int maxCrashes)
    : slots_(slots),
      restarts_(baseDelay, maxDelay, stableAfter, maxCrashes),
      planner_(registry_, slots_, journal_),
      shutdown_(registry_, journal_) {}

bool Launcher::add(const std::string& name, const std::vector<std::string>& needs) {
    return registry_.add(name, needs) != nullptr;
}

std::vector<std::string> Launcher::tick(long long now) {
    return planner_.startDue(now);
}

bool Launcher::ready(const std::string& name, long long now) {
    Strategy* strategy = registry_.find(name);
    if (strategy == nullptr || strategy->state != State::Starting) {
        return false;
    }
    slots_.giveBack();
    strategy->markReady(now);
    return true;
}

std::vector<std::string> Launcher::exited(const std::string& name, long long now) {
    Strategy* strategy = registry_.find(name);
    if (strategy == nullptr || !strategy->isUp()) {
        return {};
    }
    if (strategy->state == State::Starting) {
        slots_.giveBack();
    }
    restarts_.crashed(*strategy, now);
    return shutdown_.stopDependents(*strategy, now);
}

bool Launcher::reset(const std::string& name) {
    Strategy* strategy = registry_.find(name);
    if (strategy == nullptr || strategy->state != State::Failed) {
        return false;
    }
    restarts_.forgive(*strategy);
    return true;
}

std::optional<std::string> Launcher::state(const std::string& name) const {
    const Strategy* strategy = registry_.find(name);
    return strategy == nullptr ? std::nullopt : std::optional(nameOf(strategy->state));
}

std::vector<std::string> Launcher::journal(int since) const {
    return journal_.since(since);
}
