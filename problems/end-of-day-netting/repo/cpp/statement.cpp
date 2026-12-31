#include "statement.h"

std::vector<std::string> statement_lines(const DayLedger& ledger, const std::string& member) {
    std::vector<std::string> lines;
    const auto add = [&lines](const std::string& name, long long amount) {
        if (amount != 0) lines.push_back(name + " " + std::to_string(amount));
    };
    for (const auto& symbol : ledger.symbols(member)) add(symbol, ledger.shares(member, symbol));
    add("CASH", ledger.cash(member));
    return lines;
}
