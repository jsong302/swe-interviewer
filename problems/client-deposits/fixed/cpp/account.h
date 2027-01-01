#pragma once

#include <string>
#include <unordered_map>
#include <utility>

#include "contract.h"
#include "position.h"

/// The money and the positions of one client. Worth and need are always up to date.
class Account {
public:
    Account(std::string client, int number) : client(std::move(client)), number(number) {}

    const std::string client;
    const int number;  // in the order added

    /// Money in, or out if the amount is below zero.
    void pay(long long amount) { worth_ += amount; }

    void trade(Contract& contract, long long lots, long long price);

    long long worth() const { return worth_; }
    long long need() const { return need_; }

private:
    long long worth_ = 0;
    long long need_ = 0;
    std::unordered_map<const Product*, Position> positions_;
};
