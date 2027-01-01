#pragma once

#include <array>
#include <deque>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>

#include "account.h"
#include "calls.h"
#include "contract.h"
#include "journal.h"
#include "product.h"

/// Knows what clients have, what they need, and who is short of money.
class MarginDesk {
public:
    explicit MarginDesk(int extra) : calls_(extra, journal_) {}
    MarginDesk(const MarginDesk&) = delete;  // its parts refer to each other
    MarginDesk& operator=(const MarginDesk&) = delete;

    bool addProduct(const std::string& product, long long rate, long long spread);
    bool addContract(const std::string& contract, const std::string& product, long long price);
    bool addClient(const std::string& client);

    bool deposit(const std::string& client, long long amount);
    bool withdraw(const std::string& client, long long amount);
    bool trade(const std::string& client, const std::string& contract, long long lots, long long price);
    bool price(const std::string& contract, long long price);
    bool expire(const std::string& contract, long long price);

    /// Worth, need, and the amount of the margin call.
    std::array<long long, 3> status(const std::string& client);

    std::vector<std::string> openCalls(int count) {
        catchUp();
        return calls_.first(count);
    }
    std::vector<std::string> journal(int since) {
        catchUp();
        return journal_.since(since);
    }

private:
    /// Looks at the clients whose money has changed since the last time.
    void catchUp();

    Account* findAccount(const std::string& client);

    /// Null if the contract is unknown or can no longer be traded.
    Contract* findLive(const std::string& contract);

    std::unordered_map<std::string, Product> products_;
    std::unordered_map<std::string, Contract> contracts_;
    std::deque<Account> accounts_;  // in the order added; a deque never moves them
    std::unordered_map<std::string, Account*> byName_;
    Journal journal_;
    Calls calls_;
    std::set<const Account*> changed_;
};
