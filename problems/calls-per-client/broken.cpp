#include <algorithm>
#include <cstddef>
#include <string>
#include <unordered_map>

/** Lets each client make a number of calls per second, and short bursts on top of that. */
class CallLimiter {
public:
    CallLimiter(long long perSecond, long long burst) : perSecond_(perSecond), burst_(burst) {}

    bool allow(const std::string& name, long long now) {
        Client& client = clients_.try_emplace(name, Client{burst_, now}).first->second;
        refresh(client, now);
        if (client.left < 1) return false;
        client.left--;
        return true;
    }

    /** How long this client has to wait until a call is allowed. */
    long long waitMs(const std::string& name, long long now) {
        const auto found = clients_.find(name);
        if (found == clients_.end()) return 0;
        Client& client = found->second;
        refresh(client, now);
        if (client.left >= 1) return 0;
        const long long perCall = (1000 + perSecond_ - 1) / perSecond_;  // ms, rounded up
        return client.since + perCall - now;
    }

    /** Forgets clients with a full allowance, and returns how many are left. */
    std::size_t tidy(long long now) {
        for (auto& [name, client] : clients_) refresh(client, now);
        std::erase_if(clients_, [this](const auto& entry) { return entry.second.left == burst_; });
        return clients_.size();
    }

private:
    struct Client {
        long long left;   // calls this client may still make
        long long since;  // the time in ms at which left was brought up to date
    };

    void refresh(Client& client, long long now) const {
        const long long added = (now - client.since) * perSecond_ / 1000;
        if (added > 0 || client.left == burst_) {
            client.left = std::min(burst_, client.left + added);
            client.since = now;
        }
    }

    const long long perSecond_;
    const long long burst_;
    std::unordered_map<std::string, Client> clients_;
};
