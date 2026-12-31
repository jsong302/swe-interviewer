#include "day_ledger.h"

#include <algorithm>
#include <utility>

#include "fees.h"

void DayLedger::add(const Trade& trade, int sign) {
    const long long value = trade.value();
    add(trade.buyer, trade.symbol, sign * trade.qty, sign * (-value - fee(value)));
    add(trade.seller, trade.symbol, -sign * trade.qty, sign * (value - fee(value)));
}

void DayLedger::add(const std::string& member, const std::string& symbol, long long shares, long long cash) {
    Balance& balance = balances_[member];
    balance.shares[symbol] += shares;
    balance.cash += cash;
}

long long DayLedger::shares(const std::string& member, const std::string& symbol) const {
    const auto balance = balances_.find(member);
    if (balance == balances_.end()) return 0;
    const auto found = balance->second.shares.find(symbol);
    return found == balance->second.shares.end() ? 0 : found->second;
}

long long DayLedger::cash(const std::string& member) const {
    const auto balance = balances_.find(member);
    return balance == balances_.end() ? 0 : balance->second.cash;
}

std::vector<std::string> DayLedger::symbols(const std::string& member) const {
    std::vector<std::string> names;
    if (const auto balance = balances_.find(member); balance != balances_.end()) {
        for (const auto& [symbol, shares] : balance->second.shares) names.push_back(symbol);
    }
    return names;
}

std::vector<std::string> DayLedger::most_owing(int count) const {
    std::vector<std::pair<long long, std::string>> owing;
    for (const auto& [member, balance] : balances_) {
        if (balance.cash < 0) owing.emplace_back(balance.cash, member);
    }
    std::sort(owing.begin(), owing.end());

    std::vector<std::string> members;
    for (const auto& [cash, member] : owing) {
        if (std::ssize(members) == count) break;
        members.push_back(member);
    }
    return members;
}
