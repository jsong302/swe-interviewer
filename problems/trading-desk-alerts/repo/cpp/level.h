#pragma once

#include <string>
#include <utility>

#include "condition.h"
#include "market.h"

/// Compares a number of the market with a limit.
class Level : public Condition {
public:
    Level(const Market& market, What what, std::string symbol, bool above, long long limit)
        : market_(market), what_(what), symbol_(std::move(symbol)), above_(above), limit_(limit) {}

    Truth value() const override {
        const auto number = market_.number(what_, symbol_);
        if (!number) {
            return Truth::Unknown;
        }
        return truthOf(above_ ? *number > limit_ : *number < limit_);
    }

private:
    const Market& market_;
    What what_;
    std::string symbol_;
    bool above_;
    long long limit_;
};
