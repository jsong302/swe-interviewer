#include "calls.h"

#include <algorithm>

long long Calls::target(const Account& account) const {
    const long long need = account.need();
    return need + (need * extra_ + 99) / 100;
}

void Calls::review(const Account& account) {
    const auto call = find(account);
    if (call != open_.end()) {
        if (account.worth() >= call->target) {
            open_.erase(call);
            journal_.write("MET " + account.client);
        }
    } else if (account.worth() < account.need()) {
        open_.push_back({&account, target(account)});
        journal_.write("CALL " + text(account));
    }
}

long long Calls::amount(const Account& account) const {
    const auto call = find(account);
    return call == open_.end() ? 0 : call->target - account.worth();
}

std::vector<std::string> Calls::first(int count) const {
    std::vector<std::string> texts;
    for (const Call& call : open_) {
        if (static_cast<int>(texts.size()) == count) {
            break;
        }
        texts.push_back(text(*call.account));
    }
    return texts;
}

std::vector<Calls::Call>::const_iterator Calls::find(const Account& account) const {
    return std::ranges::find(open_, &account, &Call::account);
}

std::string Calls::text(const Account& account) const {
    return account.client + " " + std::to_string(amount(account));
}
