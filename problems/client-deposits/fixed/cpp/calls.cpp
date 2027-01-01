#include "calls.h"

#include <algorithm>
#include <iterator>

long long Calls::target(const Account& account) const {
    const long long need = account.need();
    return need + (need * extra_ + 99) / 100;
}

void Calls::review(const std::vector<const Account*>& accounts) {
    std::vector<const Account*> due;
    std::ranges::copy_if(accounts, std::back_inserter(due), [this](const Account* account) { return isDue(*account); });
    std::ranges::sort(due, {}, &Account::number);
    for (const Account* account : due) {
        review(*account);
    }
}

void Calls::review(const Account& account) {
    if (!isDue(account)) {
        return;
    }
    const auto place = places_.find(&account);
    if (place != places_.end()) {
        open_.erase(place->second);
        places_.erase(place);
        journal_.write("MET " + account.client);
    } else {
        open_[opened_] = &account;
        places_[&account] = opened_++;
        journal_.write("CALL " + text(account));
    }
}

bool Calls::isDue(const Account& account) const {
    return places_.contains(&account) ? account.worth() >= target(account) : account.worth() < account.need();
}

long long Calls::amount(const Account& account) const {
    return places_.contains(&account) ? target(account) - account.worth() : 0;
}

std::vector<std::string> Calls::first(int count) const {
    std::vector<std::string> texts;
    for (const auto& [place, account] : open_) {
        if (static_cast<int>(texts.size()) == count) {
            break;
        }
        texts.push_back(text(*account));
    }
    return texts;
}

std::string Calls::text(const Account& account) const {
    return account.client + " " + std::to_string(amount(account));
}
