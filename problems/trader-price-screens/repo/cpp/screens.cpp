#include "screens.h"

#include <algorithm>

namespace {

bool contains(const std::vector<std::string>& symbols, const std::string& symbol) {
    return std::find(symbols.begin(), symbols.end(), symbol) != symbols.end();
}

}  // namespace

bool Screens::watch(const std::string& screen, const Quote& quote) {
    auto& [watching, waiting] = screens_[screen];
    if (contains(watching, quote.symbol)) return false;
    watching.push_back(quote.symbol);
    waiting.push_back(quote.symbol);
    latest_[quote.symbol] = quote;
    return true;
}

bool Screens::unwatch(const std::string& screen, const std::string& symbol) {
    auto& [watching, waiting] = screens_[screen];
    std::erase(waiting, symbol);
    return std::erase(watching, symbol) > 0;
}

void Screens::show(const Quote& quote) {
    latest_[quote.symbol] = quote;
    const auto sent = sent_.find(quote.symbol);
    const bool is_news = sent == sent_.end() || sent->second != quote;
    for (auto& [name, screen] : screens_) {
        if (!contains(screen.watching, quote.symbol)) continue;
        if (!is_news) {
            std::erase(screen.waiting, quote.symbol);
        } else if (!contains(screen.waiting, quote.symbol)) {
            screen.waiting.push_back(quote.symbol);
        }
    }
}

std::vector<Quote> Screens::take(const std::string& screen, int count) {
    auto& waiting = screens_[screen].waiting;
    const auto end = waiting.begin() + std::min<std::ptrdiff_t>(count, std::ssize(waiting));
    std::vector<Quote> quotes;
    for (auto symbol = waiting.begin(); symbol != end; ++symbol) {
        quotes.push_back(latest_.at(*symbol));
        sent_[*symbol] = quotes.back();
    }
    waiting.erase(waiting.begin(), end);
    return quotes;
}
