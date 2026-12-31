#pragma once

#include <string>
#include <unordered_map>
#include <vector>

#include "book.h"
#include "channel.h"
#include "screens.h"

/// Builds order books from exchange messages and tells screens what has changed.
class PriceBoard {
public:
    void addSymbol(const std::string& channel, const std::string& symbol);

    // Messages from the exchange
    void update(const std::string& channel, long long number, const std::string& symbol, const std::string& side,
                long long price, long long size);
    void clear(const std::string& channel, long long number);
    bool snapshot(const std::string& symbol, long long number, const std::vector<PriceAndSize>& bids,
                  const std::vector<PriceAndSize>& asks);

    // Requests from screens
    bool watch(const std::string& screen, const std::string& symbol);
    bool unwatch(const std::string& screen, const std::string& symbol);
    std::vector<std::string> poll(const std::string& screen, int count);
    std::string quote(const std::string& symbol) const;

private:
    /// Handles the next message of a channel. It is about these symbols.
    void receive(Channel& channel, const Message& message, const std::vector<std::string>& symbols);
    void show(const std::string& symbol);

    std::unordered_map<std::string, Channel> channels_;
    std::unordered_map<std::string, std::string> channel_of_;  // by symbol
    std::unordered_map<std::string, Book> books_;
    Screens screens_;
};
