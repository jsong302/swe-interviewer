#pragma once

#include <string>
#include <vector>

#include "trade.h"

/// What was booked on one day: who gets or owes shares and cash.
class DayLedger {
public:
    void book(const Trade& trade);

    long long shares(const std::string& member, const std::string& symbol) const;
    long long cash(const std::string& member) const;

    /// The symbols with an entry for this member, from A to Z.
    std::vector<std::string> symbols(const std::string& member) const;

    /// The members who owe the most cash, the largest debt first.
    std::vector<std::string> most_owing(int count) const;

private:
    struct Entry {
        std::string member;
        std::string symbol;
        long long shares;  // above zero: the member receives them
        long long cash;
    };

    std::vector<Entry> entries_;
};
