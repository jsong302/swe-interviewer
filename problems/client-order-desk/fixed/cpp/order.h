#pragma once

#include <string>

enum class Side { buy, sell };

enum class State {
    working,     // at the exchange
    cancelling,  // we asked for a cancel, no answer yet
    done,        // completely filled, or cancelled
};

/// One client order, from the moment we accept it until nothing more can happen to it.
struct Order {
    std::string id;
    std::string client;
    std::string symbol;
    Side side;
    long long qty;
    long long filled = 0;
    State state = State::working;
    long long place = 0;  // in the queue, set by the store

    /// Shares that are not filled yet.
    long long open() const { return qty - filled; }

    void fill(long long shares) {
        filled += shares;
        if (open() == 0) state = State::done;
    }
};
