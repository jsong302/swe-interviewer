#include <algorithm>
#include <cstddef>
#include <string>
#include <unordered_map>

/** Lets each client make a number of calls per second, and short bursts on top of that. */
class CallLimiter {
public:
    CallLimiter(long long perSecond, long long burst) : perSecond_(perSecond), burst_(burst * call) {}

    bool allow(const std::string& name, long long now) {
        Client& client = clients_.try_emplace(name, Client{burst_, now}).first->second;
        refresh(client, now);
        if (client.left < call) return false;
        client.left -= call;
        return true;
    }

    /** How long this client has to wait until a call is allowed. */
    long long waitMs(const std::string& name, long long now) {
        const auto found = clients_.find(name);
        if (found == clients_.end()) return 0;
        Client& client = found->second;
        refresh(client, now);
        const long long missing = call - client.left;
        return missing <= 0 ? 0 : (missing + perSecond_ - 1) / perSecond_;  // rounded up
    }

    /** Forgets clients with a full allowance, and returns how many are left. */
    std::size_t tidy(long long now) {
        for (auto& [name, client] : clients_) refresh(client, now);
        std::erase_if(clients_, [this](const auto& entry) { return entry.second.left == burst_; });
        return clients_.size();
    }

private:
    static constexpr long long call = 1000;  // one call, in thousandths

    struct Client {
        long long left;   // what this client may still use, in thousandths of a call
        long long since;  // the time in ms at which left was brought up to date
    };

    void refresh(Client& client, long long now) const {
        client.left = std::min(burst_, client.left + (now - client.since) * perSecond_);
        client.since = now;
    }

    const long long perSecond_;  // also the thousandths of a call added in each ms
    const long long burst_;
    std::unordered_map<std::string, Client> clients_;
};
