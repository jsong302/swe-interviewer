#include "screens.h"

#include <utility>

void WaitingLine::join(const std::string& symbol) {
    if (places_.contains(symbol)) return;
    places_[symbol] = line_.insert(line_.end(), symbol);
}

void WaitingLine::leave(const std::string& symbol) {
    const auto place = places_.find(symbol);
    if (place == places_.end()) return;
    line_.erase(place->second);
    places_.erase(place);
}

std::string WaitingLine::pop_first() {
    std::string symbol = std::move(line_.front());
    line_.pop_front();
    places_.erase(symbol);
    return symbol;
}

bool Screens::watch(const std::string& name, const Quote& quote) {
    Screen& screen = screens_[name];
    if (!screen.watching.insert(quote.symbol).second) return false;
    screen.waiting.join(quote.symbol);
    watchers_[quote.symbol].insert(&screen);
    latest_[quote.symbol] = quote;
    return true;
}

bool Screens::unwatch(const std::string& name, const std::string& symbol) {
    Screen& screen = screens_[name];
    if (screen.watching.erase(symbol) == 0) return false;
    screen.waiting.leave(symbol);
    screen.sent.erase(symbol);
    watchers_[symbol].erase(&screen);
    return true;
}

void Screens::show(const Quote& quote) {
    Quote& latest = latest_[quote.symbol];
    if (latest == quote) return;
    latest = quote;
    for (Screen* screen : watchers_[quote.symbol]) {
        const auto sent = screen->sent.find(quote.symbol);
        if (sent != screen->sent.end() && sent->second == quote) {
            screen->waiting.leave(quote.symbol);
        } else {
            screen->waiting.join(quote.symbol);
        }
    }
}

std::vector<Quote> Screens::take(const std::string& name, int count) {
    Screen& screen = screens_[name];
    std::vector<Quote> quotes;
    while (!screen.waiting.empty() && std::ssize(quotes) < count) {
        const std::string symbol = screen.waiting.pop_first();
        quotes.push_back(latest_.at(symbol));
        screen.sent.insert_or_assign(symbol, quotes.back());
    }
    return quotes;
}
