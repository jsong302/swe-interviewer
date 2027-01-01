#pragma once

#include <array>
#include <deque>
#include <string>
#include <unordered_map>
#include <vector>

#include "account.h"
#include "book.h"
#include "exchange.h"
#include "fees.h"
#include "history.h"
#include "order.h"

/// Trades on past prices, one bar at a time, and keeps the accounts.
class Simulator {
public:
    Simulator(long long cash, long long delay, int share, long long rate, long long minimum);
    Simulator(const Simulator&) = delete;  // the books point to the orders
    Simulator& operator=(const Simulator&) = delete;

    int place(const std::string& symbol, const std::string& side, long long quantity, long long limit, long long now);
    bool cancel(int order, long long now);
    std::vector<std::string> bar(const std::string& symbol, long long start, long long end, long long first,
                                 long long high, long long low, long long last, long long volume);

    void split(const std::string& symbol, long long ratio);

    /// Shares traded and fee.
    std::array<long long, 2> order(int order) const;
    long long position(const std::string& symbol) const { return account_.shares(symbol); }

    /// Cash, value of all shares, costs and deepest fall.
    std::array<long long, 4> result() const;

private:
    bool isKnown(int number) const { return number >= 1 && number <= static_cast<int>(orders_.size()); }

    long long delay_;
    Exchange exchange_;
    Fees fees_;
    Account account_;
    History history_;
    std::deque<Order> orders_;  // a deque never moves them, so pointers stay valid
    std::unordered_map<std::string, Book> books_;
};
