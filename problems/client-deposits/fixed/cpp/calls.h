#pragma once

#include <map>
#include <string>
#include <unordered_map>
#include <vector>

#include "account.h"
#include "journal.h"

/// The open margin calls, in the order they were opened.
class Calls {
public:
    Calls(long long extra, Journal& journal) : extra_(extra), journal_(journal) {}

    long long target(const Account& account) const;

    /// Opens and ends the margin calls of these clients, where it is time to.
    void review(const std::vector<const Account*>& accounts);

    /// Opens or ends the margin call of a client, if it is time to.
    void review(const Account& account);

    /// What the client still has to send, or 0 without an open call.
    long long amount(const Account& account) const;

    std::vector<std::string> first(int count) const;

private:
    bool isDue(const Account& account) const;
    std::string text(const Account& account) const;

    long long extra_;
    Journal& journal_;
    long long opened_ = 0;  // how many so far
    std::map<long long, const Account*> open_;
    std::unordered_map<const Account*, long long> places_;  // where each of them is in open_
};
