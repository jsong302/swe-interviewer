#include "margin_desk.h"

#include <algorithm>
#include <iterator>
#include <ranges>

namespace {

std::vector<const Account*> holdersOf(const Contract& contract) {
    std::vector<const Account*> accounts;
    std::ranges::copy(contract.holders | std::views::keys, std::back_inserter(accounts));
    return accounts;
}

}  // namespace

bool MarginDesk::addProduct(const std::string& product, long long rate, long long spread) {
    return products_.try_emplace(product, Product{rate, spread}).second;
}

bool MarginDesk::addContract(const std::string& contract, const std::string& product, long long price) {
    const auto found = products_.find(product);
    return found != products_.end() && contracts_.try_emplace(contract, Contract{found->second, price}).second;
}

bool MarginDesk::addClient(const std::string& client) {
    if (byName_.contains(client)) {
        return false;
    }
    byName_[client] = &accounts_.emplace_back(client, static_cast<int>(accounts_.size()));
    return true;
}

bool MarginDesk::deposit(const std::string& client, long long amount) {
    Account* account = findAccount(client);
    if (account == nullptr) {
        return false;
    }
    account->pay(amount);
    calls_.review(*account);
    return true;
}

bool MarginDesk::withdraw(const std::string& client, long long amount) {
    Account* account = findAccount(client);
    if (account == nullptr || account->worth() - amount < calls_.target(*account)) {
        return false;
    }
    account->pay(-amount);
    return true;
}

bool MarginDesk::trade(const std::string& client, const std::string& contract, long long lots, long long price) {
    Account* account = findAccount(client);
    Contract* traded = findLive(contract);
    if (account == nullptr || traded == nullptr) {
        return false;
    }
    account->trade(*traded, lots, price);
    calls_.review(*account);
    return true;
}

bool MarginDesk::price(const std::string& contract, long long price) {
    Contract* found = findLive(contract);
    if (found == nullptr) {
        return false;
    }
    found->moveTo(price);
    for (const Account* account : holdersOf(*found)) {
        changed_.insert(account);
    }
    return true;
}

bool MarginDesk::expire(const std::string& contract, long long price) {
    Contract* found = findLive(contract);
    if (found == nullptr) {
        return false;
    }
    found->moveTo(price);
    const std::vector<const Account*> affected = holdersOf(*found);
    while (!found->holders.empty()) {
        const auto [account, lots] = *found->holders.begin();
        account->trade(*found, -lots, price);
    }
    found->expired = true;
    calls_.review(affected);
    return true;
}

std::array<long long, 3> MarginDesk::status(const std::string& client) {
    catchUp();
    const auto found = byName_.find(client);
    if (found == byName_.end()) {
        return {};
    }
    const Account& account = *found->second;
    return {account.worth(), account.need(), calls_.amount(account)};
}

Account* MarginDesk::findAccount(const std::string& client) {
    const auto found = byName_.find(client);
    return found == byName_.end() ? nullptr : found->second;
}

Contract* MarginDesk::findLive(const std::string& contract) {
    const auto found = contracts_.find(contract);
    return found == contracts_.end() || found->second.expired ? nullptr : &found->second;
}

void MarginDesk::catchUp() {
    calls_.review({changed_.begin(), changed_.end()});
    changed_.clear();
}
