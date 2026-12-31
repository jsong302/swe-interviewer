#include "settlement_desk.h"

#include "statement.h"

bool SettlementDesk::trade(const std::string& id, const std::string& buyer, const std::string& seller,
                           const std::string& symbol, long long qty, long long price) {
    if (trades_.find(id)) return false;
    Trade trade{id, buyer, seller, symbol, qty, price};
    if (const auto change = early_.take(id)) {
        trade = change->is_cancel ? trade.now(Status::cancelled)  // remembered, because the trade may be sent again
                                  : trade.amended(change->version, change->qty, change->price);
    }
    replace(std::nullopt, trade);
    return trade.status == Status::counts;
}

bool SettlementDesk::amend(const std::string& id, int version, long long qty, long long price) {
    const auto trade = trades_.find(id);
    if (!trade) {
        early_.keep(id, {.version = version, .is_cancel = false, .qty = qty, .price = price});
        return false;
    }
    if (trade->status == Status::cancelled || version <= trade->version) return false;
    replace(trade, trade->amended(version, qty, price));
    return true;
}

bool SettlementDesk::cancel(const std::string& id, int version) {
    const auto trade = trades_.find(id);
    if (!trade) {
        early_.keep(id, {.version = version, .is_cancel = true});
        return false;
    }
    if (trade->status == Status::cancelled) return false;
    replace(trade, trade->now(Status::cancelled));
    return true;
}

bool SettlementDesk::hold(const std::string& id) {
    return switch_status(id, Status::counts, Status::on_hold);
}

bool SettlementDesk::release(const std::string& id) {
    return switch_status(id, Status::on_hold, Status::counts);
}

bool SettlementDesk::switch_status(const std::string& id, Status before, Status after) {
    const auto trade = trades_.find(id);
    if (!trade || trade->status != before) return false;
    replace(trade, trade->now(after));
    return true;
}

void SettlementDesk::replace(const std::optional<Trade>& old, const Trade& next) {
    trades_.put(next);
    if (old && (old->status == Status::counts || next.status == Status::cancelled)) days_.back().take_back(*old);
    if (next.status == Status::counts) days_.back().book(next);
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
