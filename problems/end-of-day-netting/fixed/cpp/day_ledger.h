#pragma once

#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

#include "trade.h"

/// What was booked on one day: who gets or owes shares and cash.
class DayLedger {
public:
    void book(const Trade& trade) { add(trade, 1); }
    void take_back(const Trade& trade) { add(trade, -1); }

    long long shares(const std::string& member, const std::string& symbol) const;
    long long cash(const std::string& member) const;

    /// The symbols with an entry for this member, from A to Z.
    std::vector<std::string> symbols(const std::string& member) const;

    /// The members who owe the most cash, the largest debt first.
    std::vector<std::string> most_owing(int count) const;

private:
    struct Balance {
        std::map<std::string, long long> shares;  // by symbol
        long long cash = 0;
    };

    void add(const Trade& trade, int sign);
    void add(const std::string& member, const std::string& symbol, long long shares, long long cash);

    std::unordered_map<std::string, Balance> balances_;  // by member
    std::set<std::pair<long long, std::string>> owing_;  // cash below zero, and member
};
