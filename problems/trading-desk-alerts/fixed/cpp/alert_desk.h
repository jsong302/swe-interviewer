#pragma once

#include <deque>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

#include "alert.h"
#include "history.h"
#include "market.h"
#include "reader.h"

/// Follows one trading desk and records the alerts that fire.
class AlertDesk {
public:
    AlertDesk() = default;
    AlertDesk(const AlertDesk&) = delete;  // conditions refer to its market
    AlertDesk& operator=(const AlertDesk&) = delete;

    bool addCondition(const std::string& name, const std::string& text);
    bool change(const std::string& condition, const std::string& text);
    bool addAlert(const std::string& name, const std::string& when, const std::string& again);

    void price(const std::string& symbol, long long price);
    void noPrice(const std::string& symbol);
    void order(const std::string& symbol, long long shares);
    void cancel(const std::string& symbol, long long shares);
    void fill(const std::string& symbol, const std::string& side, long long shares);

    /// Empty if the value is unknown or the condition does not exist.
    std::optional<bool> value(const std::string& condition) const;

    bool isArmed(const std::string& alert) const;
    std::vector<std::string> fired(int since) const { return history_.since(since); }

private:
    /// Ends a step that gave these conditions another value.
    void look(const std::vector<Condition*>& changed);

    Market market_;
    Conditions conditions_;
    Reader reader_{market_, conditions_};
    std::deque<Alert> alerts_;  // in the order added; a deque never moves them
    std::unordered_map<std::string, Alert*> byName_;
    History history_;
};
