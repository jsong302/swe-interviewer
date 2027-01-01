#include "simulator.h"

#include <optional>

Simulator::Simulator(long long cash, long long delay, int share, long long rate, long long minimum)
    : delay_(delay), exchange_(share), fees_(rate, minimum), account_(cash), history_(cash) {}

int Simulator::place(const std::string& symbol, const std::string& side, long long quantity, long long limit,
                     long long now) {
    const int number = static_cast<int>(orders_.size()) + 1;
    const auto wanted = limit == 0 ? std::nullopt : std::optional(limit);
    Order& order = orders_.emplace_back(Order{number, sideOf(side), quantity, wanted, now + delay_});
    books_[symbol].add(order);
    return number;
}

bool Simulator::cancel(int order, long long now) {
    if (!isKnown(order)) {
        return false;
    }
    Order& found = orders_[order - 1];
    if (found.left() == 0 || found.cancelled) {
        return false;
    }
    found.cancelled = now + delay_;
    return true;
}

std::vector<std::string> Simulator::bar(const std::string& symbol, long long start, long long end, long long first,
                                        long long high, long long low, long long last, long long volume) {
    std::vector<std::string> said;
    for (const auto& [order, quantity, price] :
         exchange_.match(books_[symbol], {start, end, first, high, low, last, volume})) {
        const long long fee = fees_.charge(*order);
        account_.trade(symbol, order->side, quantity, price, fee);
        said.push_back(std::to_string(order->number) + " " + std::to_string(quantity) + " " + std::to_string(price));
    }
    account_.mark(symbol, last);
    history_.add(account_.cash() + account_.value());
    return said;
}

void Simulator::split(const std::string& symbol, long long ratio) {
    books_[symbol].split(ratio);
    account_.split(symbol, ratio);
}

std::array<long long, 2> Simulator::order(int order) const {
    if (!isKnown(order)) {
        return {0, 0};
    }
    const Order& found = orders_[order - 1];
    return {found.traded, found.fee};
}

std::array<long long, 4> Simulator::result() const {
    return {account_.cash(), account_.value(), account_.costs(), history_.deepestFall()};
}
