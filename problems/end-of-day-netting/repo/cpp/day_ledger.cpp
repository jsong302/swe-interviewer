#include "day_ledger.h"

#include <algorithm>
#include <set>
#include <utility>

#include "fees.h"

void DayLedger::book(const Trade& trade) {
    const long long value = trade.value();
    entries_.push_back({trade.buyer, trade.symbol, trade.qty, -value - fee(value)});
    entries_.push_back({trade.seller, trade.symbol, -trade.qty, value - fee(value)});
}

long long DayLedger::shares(const std::string& member, const std::string& symbol) const {
    long long total = 0;
    for (const Entry& entry : entries_) {
        if (entry.member == member && entry.symbol == symbol) total += entry.shares;
    }
    return total;
}

long long DayLedger::cash(const std::string& member) const {
    long long total = 0;
    for (const Entry& entry : entries_) {
        if (entry.member == member) total += entry.cash;
    }
    return total;
}

std::vector<std::string> DayLedger::symbols(const std::string& member) const {
    std::set<std::string> names;
    for (const Entry& entry : entries_) {
        if (entry.member == member) names.insert(entry.symbol);
    }
    return {names.begin(), names.end()};
}

std::vector<std::string> DayLedger::most_owing(int count) const {
    std::set<std::string> members;
    for (const Entry& entry : entries_) members.insert(entry.member);

    std::vector<std::pair<long long, std::string>> owing;
    for (const auto& member : members) {
        if (const long long balance = cash(member); balance < 0) owing.emplace_back(balance, member);
    }
    std::sort(owing.begin(), owing.end());

    std::vector<std::string> result;
    for (const auto& [balance, member] : owing) {
        if (std::ssize(result) == count) break;
        result.push_back(member);
    }
    return result;
}
