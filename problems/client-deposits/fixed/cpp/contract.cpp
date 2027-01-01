#include "contract.h"

#include "account.h"

long long Contract::lotsOf(Account& account) const {
    const auto held = holders.find(&account);
    return held == holders.end() ? 0 : held->second;
}

void Contract::hold(Account& account, long long lots) {
    if (lots == 0) {
        holders.erase(&account);
    } else {
        holders[&account] = lots;
    }
}

void Contract::moveTo(long long newPrice) {
    for (const auto& [account, lots] : holders) {
        account->pay(lots * (newPrice - price));
    }
    price = newPrice;
}
