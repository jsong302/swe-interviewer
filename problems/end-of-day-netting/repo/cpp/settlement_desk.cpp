#include "settlement_desk.h"

#include "statement.h"

bool SettlementDesk::trade(const std::string& id, const std::string& buyer, const std::string& seller,
                           const std::string& symbol, long long qty, long long price) {
    if (trades_.find(id)) return false;
    Trade trade{id, buyer, seller, symbol, qty, price};
    if (const auto change = early_.take(id)) {
        if (change->is_cancel) return false;
        trade.version = change->version;
        trade.qty = change->qty;
        trade.price = change->price;
    }
    trades_.put(trade);
    days_.back().book(trade);
    return true;
}

bool SettlementDesk::amend(const std::string& id, int version, long long qty, long long price) {
    const auto trade = trades_.find(id);
    if (!trade) {
        early_.keep(id, {.version = version, .is_cancel = false, .qty = qty, .price = price});
        return false;
    }
    if (version <= trade->version) return false;
    Trade amended = *trade;
    amended.version = version;
    amended.qty = qty;
    amended.price = price;
    trades_.put(amended);
    days_.back().book(trade->opposite());
    days_.back().book(amended);
    return true;
}

bool SettlementDesk::cancel(const std::string& id, int version) {
    const auto trade = trades_.find(id);
    if (!trade) {
        early_.keep(id, {.version = version, .is_cancel = true});
        return false;
    }
    trades_.remove(id);
    days_.back().book(trade->opposite());
    return true;
}

int SettlementDesk::closeDay() {
    days_.emplace_back();
    return static_cast<int>(days_.size()) - 1;
}

long long SettlementDesk::shares(const std::string& member, const std::string& symbol) const {
    return days_.back().shares(member, symbol);
}

long long SettlementDesk::cash(const std::string& member) const {
    return days_.back().cash(member);
}

std::vector<std::string> SettlementDesk::mostOwing(int count) const {
    return days_.back().most_owing(count);
}

std::vector<std::string> SettlementDesk::statement(int day, const std::string& member) const {
    return statement_lines(days_.at(day - 1), member);
}
