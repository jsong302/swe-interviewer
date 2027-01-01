#pragma once

#include <string>
#include <unordered_map>
#include <utility>

#include "position.h"

/// The money and the positions of one client.
class Account {
public:
    explicit Account(std::string client) : client(std::move(client)) {}

    const std::string client;

    /// Money in, or out if the amount is below zero.
    void pay(long long amount) { cash_ += amount; }

    void trade(const Contract& contract, long long lots, long long price);

    long long worth() const;
    long long need() const;

private:
    long long cash_ = 0;
    std::unordered_map<const Product*, Position> positions_;
};
