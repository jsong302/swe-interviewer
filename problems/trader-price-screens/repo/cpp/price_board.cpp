#include "price_board.h"

void PriceBoard::addSymbol(const std::string& channel, const std::string& symbol) {
    channels_[channel].add(symbol);
    channel_of_[symbol] = channel;
    books_.emplace(symbol, Book(symbol));
}

void PriceBoard::update(const std::string& channel, long long number, const std::string& symbol,
                        const std::string& side, long long price, long long size) {
    const Arrival arrival = channels_.at(channel).arrive(number);
    if (arrival == Arrival::old) return;
    Book& book = books_.at(symbol);
    if (arrival == Arrival::after_gap) book.on_gap();
    book.on_update({number, side == "BID" ? Side::bid : Side::ask, price, size});
    show(symbol);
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

void PriceBoard::show(const std::string& symbol) {
    screens_.show(books_.at(symbol).quote());
}
