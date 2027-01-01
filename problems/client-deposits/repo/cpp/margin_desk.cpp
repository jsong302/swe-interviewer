#include "margin_desk.h"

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
    byName_[client] = &accounts_.emplace_back(client);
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
    const auto traded = contracts_.find(contract);
    if (account == nullptr || traded == contracts_.end()) {
        return false;
    }
    account->trade(traded->second, lots, price);
    calls_.review(*account);
    return true;
}

bool MarginDesk::price(const std::string& contract, long long price) {
    const auto found = contracts_.find(contract);
    if (found == contracts_.end()) {
        return false;
    }
    found->second.price = price;
    for (const Account& account : accounts_) {
        calls_.review(account);
    }
    return true;
}

std::array<long long, 3> MarginDesk::status(const std::string& client) const {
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
