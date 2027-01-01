#include "alert_desk.h"

#include <utility>

#include "changes.h"

bool AlertDesk::addCondition(const std::string& name, const std::string& text) {
    const int number = static_cast<int>(conditions_.size());
    auto form = reader_.read(text, number);
    return form != nullptr && conditions_.try_emplace(name, number, std::move(form)).second;
}

bool AlertDesk::change(const std::string& condition, const std::string& text) {
    const auto found = conditions_.find(condition);
    if (found == conditions_.end()) {
        return false;
    }
    auto form = reader_.read(text, found->second.number);
    if (form == nullptr) {
        return false;
    }
    found->second.replace(std::move(form));
    look({&found->second});
    for (Alert* alert : found->second.alerts) {
        alert->start();
    }
    return true;
}

bool AlertDesk::addAlert(const std::string& name, const std::string& when, const std::string& again) {
    const auto whenFound = conditions_.find(when);
    const auto againFound = conditions_.find(again);
    if (byName_.contains(name) || whenFound == conditions_.end() || againFound == conditions_.end()) {
        return false;
    }
    const int number = static_cast<int>(alerts_.size());
    byName_[name] = &alerts_.emplace_back(name, number, whenFound->second, againFound->second);
    return true;
}

void AlertDesk::price(const std::string& symbol, long long price) {
    look(market_.set(What::Price, symbol, price));
}

void AlertDesk::noPrice(const std::string& symbol) {
    look(market_.set(What::Price, symbol, std::nullopt));
}

void AlertDesk::order(const std::string& symbol, long long shares) {
    look(market_.add(What::Open, symbol, shares));
}

void AlertDesk::cancel(const std::string& symbol, long long shares) {
    look(market_.add(What::Open, symbol, -shares));
}

void AlertDesk::fill(const std::string& symbol, const std::string& side, long long shares) {
    std::vector<Condition*> changed = market_.add(What::Position, symbol, side == "buy" ? shares : -shares);
    const std::vector<Condition*> more = market_.add(What::Open, symbol, -shares);
    changed.insert(changed.end(), more.begin(), more.end());
    look(changed);
}

std::optional<bool> AlertDesk::value(const std::string& condition) const {
    const auto found = conditions_.find(condition);
    const Truth value = found == conditions_.end() ? Truth::Unknown : found->second.value();
    return value == Truth::Unknown ? std::nullopt : std::optional(value == Truth::True);
}

bool AlertDesk::isArmed(const std::string& alert) const {
    const auto found = byName_.find(alert);
    return found != byName_.end() && found->second->isArmed();
}

void AlertDesk::look(const std::vector<Condition*>& changed) {
    for (Alert* alert : carryOn(changed)) {
        if (alert->look()) {
            history_.add(alert->name);
        }
    }
}
