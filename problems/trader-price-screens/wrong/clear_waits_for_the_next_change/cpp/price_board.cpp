#include "price_board.h"

void PriceBoard::addSymbol(const std::string& channel, const std::string& symbol) {
    channels_[channel].add(symbol);
    channel_of_[symbol] = channel;
    books_.emplace(symbol, Book(symbol));
}

void PriceBoard::update(const std::string& channel, long long number, const std::string& symbol,
                        const std::string& side, long long price, long long size) {
    receive(channels_.at(channel), LevelUpdate{number, side == "BID" ? Side::bid : Side::ask, price, size}, {symbol});
}

void PriceBoard::clear(const std::string& channel, long long number) {
    receive(channels_.at(channel), Clear{number}, {});
    for (const auto& symbol : channels_.at(channel).symbols()) books_.at(symbol).on_message(Clear{number});
}

bool PriceBoard::snapshot(const std::string& symbol, long long number, const std::vector<PriceAndSize>& bids,
                          const std::vector<PriceAndSize>& asks) {
    if (number < channels_.at(channel_of_.at(symbol)).last_missing()) return false;
    const bool used = books_.at(symbol).on_snapshot(number, bids, asks);
    show(symbol);
    return used;
}

bool PriceBoard::watch(const std::string& screen, const std::string& symbol) {
    return screens_.watch(screen, books_.at(symbol).quote());
}

bool PriceBoard::unwatch(const std::string& screen, const std::string& symbol) {
    return screens_.unwatch(screen, symbol);
}

std::vector<std::string> PriceBoard::poll(const std::string& screen, int count) {
    std::vector<std::string> texts;
    for (const Quote& quote : screens_.take(screen, count)) texts.push_back(quote.text());
    return texts;
}

std::string PriceBoard::quote(const std::string& symbol) const {
    return books_.at(symbol).quote().text();
}

void PriceBoard::receive(Channel& channel, const Message& message, const std::vector<std::string>& symbols) {
    const Arrival arrival = channel.arrive(number_of(message));
    if (arrival == Arrival::old) return;
    // After a gap, the missing message can have been about any symbol of the channel.
    const bool after_gap = arrival == Arrival::after_gap;
    const auto& changed = after_gap ? channel.symbols() : symbols;
    if (after_gap) {
        for (const auto& symbol : changed) books_.at(symbol).on_gap();
    }
    for (const auto& symbol : symbols) books_.at(symbol).on_message(message);
    for (const auto& symbol : changed) show(symbol);
}

void PriceBoard::show(const std::string& symbol) {
    screens_.show(books_.at(symbol).quote());
}
