#pragma once

#include <map>
#include <optional>
#include <unordered_set>
#include <vector>

class Condition;

/// One number of the market, and the conditions that compare it with a limit.
///
/// Each condition has a step: its value differs between the numbers below the step and those from the step on.
class Ladder {
public:
    explicit Ladder(std::optional<long long> number) : number_(number) {}

    /// Empty if it is not known.
    std::optional<long long> number() const { return number_; }

    void add(long long step, Condition& condition);
    void remove(long long step, Condition& condition);

    /// Returns the conditions whose value is different now.
    std::vector<Condition*> moveTo(std::optional<long long> number);

private:
    std::optional<long long> number_;
    std::map<long long, std::unordered_set<Condition*>> steps_;
};
