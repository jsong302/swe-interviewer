#pragma once

#include <list>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

#include "quote.h"

/// Symbols that wait to be sent, the longest waiting first. A symbol keeps its place until it leaves.
class WaitingLine {
public:
    bool empty() const { return line_.empty(); }
    void join(const std::string& symbol);
    void leave(const std::string& symbol);
    std::string pop_first();

private:
    std::list<std::string> line_;
    std::unordered_map<std::string, std::list<std::string>::iterator> places_;
};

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
        std::unordered_set<std::string> watching;
        WaitingLine waiting;
        std::unordered_map<std::string, Quote> sent;  // what it shows now
    };

    std::unordered_map<std::string, Screen> screens_;
    std::unordered_map<std::string, std::unordered_set<Screen*>> watchers_;  // by symbol; screens never move
    std::unordered_map<std::string, Quote> latest_;  // by symbol
};
