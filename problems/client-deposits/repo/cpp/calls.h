#pragma once

#include <string>
#include <vector>

#include "account.h"
#include "journal.h"

/// The open margin calls, in the order they were opened.
class Calls {
public:
    Calls(long long extra, Journal& journal) : extra_(extra), journal_(journal) {}

    long long target(const Account& account) const;

    /// Opens or ends the margin call of a client, if it is time to.
    void review(const Account& account);

    /// What the client still has to send, or 0 without an open call.
    long long amount(const Account& account) const;

    std::vector<std::string> first(int count) const;

private:
    struct Call {
        const Account* account;
        long long target;
    };

    std::vector<Call>::const_iterator find(const Account& account) const;
    std::string text(const Account& account) const;

    long long extra_;
    Journal& journal_;
    std::vector<Call> open_;
};
