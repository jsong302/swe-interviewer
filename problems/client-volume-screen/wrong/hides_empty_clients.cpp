// stage: 1
#include <map>
#include <string>
#include <vector>

class ClientVolumes {
public:
    explicit ClientVolumes(int usualLimit) : usualLimit_(usualLimit) {}

    void setUsualLimit(int limit) { usualLimit_ = limit; }
    void setLimit(const std::string& client, int limit) { limits_[client] = limit; }

    // The most shares that this client may trade today.
    int limit(const std::string& client) const {
        const auto own = limits_.find(client);
        return own == limits_.end() ? usualLimit_ : own->second;
    }
    int volume(const std::string& client) { return volumes_[client]; }

    // Accepts the trade and returns true, or refuses it because it would pass the limit.
    bool trade(const std::string& client, int size) {
        int& volume = volumes_[client];
        if (volume + size > limit(client)) return false;
        volume += size;
        total_ += size;
        return true;
    }

    std::vector<std::string> clients() const {
        std::vector<std::string> names;
        for (const auto& [name, volume] : volumes_) {
            if (volume > 0) names.push_back(name);
        }
        return names;
    }
    int average() const { return volumes_.empty() ? 0 : total_ / static_cast<int>(volumes_.size()); }

private:
    int usualLimit_;
    int total_ = 0;                       // accepted shares of all clients
    std::map<std::string, int> limits_;   // the clients that have a limit of their own
    std::map<std::string, int> volumes_;  // accepted shares of each client
};
