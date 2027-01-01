#include "alert_desk.h"

#include <utility>

bool AlertDesk::addCondition(const std::string& name, const std::string& text) {
    auto condition = reader_.read(text);
    return condition != nullptr && conditions_.try_emplace(name, std::move(condition)).second;
}

bool AlertDesk::addAlert(const std::string& name, const std::string& when, const std::string& again) {
    const auto whenFound = conditions_.find(when);
    const auto againFound = conditions_.find(again);
    if (byName_.contains(name) || whenFound == conditions_.end() || againFound == conditions_.end()) {
        return false;
    }
    byName_[name] = &alerts_.emplace_back(name, *whenFound->second, *againFound->second);
    return true;
}

void AlertDesk::price(const std::string& symbol, long long price) {
    market_.set(What::Price, symbol, price);
    look();
}

void AlertDesk::noPrice(const std::string& symbol) {
    market_.forget(What::Price, symbol);
    look();
}

void AlertDesk::order(const std::string& symbol, long long shares) { add(What::Open, symbol, shares); }

void AlertDesk::cancel(const std::string& symbol, long long shares) { add(What::Open, symbol, -shares); }

void AlertDesk::fill(const std::string& symbol, const std::string& side, long long shares) {
    add(What::Position, symbol, side == "buy" ? shares : -shares);
    add(What::Open, symbol, -shares);
}

std::optional<bool> AlertDesk::value(const std::string& condition) const {
    const auto found = conditions_.find(condition);
    const Truth value = found == conditions_.end() ? Truth::Unknown : found->second->value();
    return value == Truth::Unknown ? std::nullopt : std::optional(value == Truth::True);
}

bool AlertDesk::isArmed(const std::string& alert) const {
    const auto found = byName_.find(alert);
    return found != byName_.end() && found->second->isArmed();
}

void AlertDesk::add(What what, const std::string& symbol, long long shares) {
    market_.set(what, symbol, market_.number(what, symbol).value_or(0) + shares);
    look();
}

void AlertDesk::look() {
    for (Alert& alert : alerts_) {
        if (alert.look()) {
            history_.add(alert.name);
        }
    }
}
