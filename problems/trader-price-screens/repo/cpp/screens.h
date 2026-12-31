#pragma once

#include <string>
#include <unordered_map>
#include <vector>

#include "quote.h"

/// Knows what every screen is watching, and what it still has to be sent.
class Screens {
public:
    bool watch(const std::string& screen, const Quote& quote);
    bool unwatch(const std::string& screen, const std::string& symbol);

    /// The quote of this symbol may have changed.
    void show(const Quote& quote);

    /// The next quotes to send to this screen.
    std::vector<Quote> take(const std::string& screen, int count);

private:
    struct Screen {
        std::vector<std::string> watching;
        std::vector<std::string> waiting;
    };

    std::unordered_map<std::string, Screen> screens_;
    std::unordered_map<std::string, Quote> latest_;  // by symbol
    std::unordered_map<std::string, Quote> sent_;
};
