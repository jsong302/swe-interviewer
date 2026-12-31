#pragma once

#include <optional>
#include <string>
#include <vector>

#include "day_ledger.h"
#include "early_changes.h"
#include "trade_store.h"

/// Nets the trades of each day and tells the members what they get and what they owe.
class SettlementDesk {
public:
    // Messages from the exchange
    bool trade(const std::string& id, const std::string& buyer, const std::string& seller, const std::string& symbol,
               long long qty, long long price);
    bool amend(const std::string& id, int version, long long qty, long long price);
    bool cancel(const std::string& id, int version);

    // Requests from our own staff
    bool hold(const std::string& id);
    bool release(const std::string& id);

    // The end of the day
    int closeDay();

    // Questions
    long long shares(const std::string& member, const std::string& symbol) const;
    long long cash(const std::string& member) const;
    std::vector<std::string> mostOwing(int count) const;
    std::vector<std::string> statement(int day, const std::string& member) const;

private:
    bool switch_status(const std::string& id, Status before, Status after);

    /// The only place where trades are booked: the open day gets the difference between the two.
    void replace(const std::optional<Trade>& old, const Trade& next);

    TradeStore trades_;
    EarlyChanges early_;
    std::vector<DayLedger> days_{DayLedger{}};  // the last one is open
};
