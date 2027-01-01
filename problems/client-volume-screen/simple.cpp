#include <algorithm>
#include <set>
#include <string>
#include <utility>
#include <vector>

// Keeps every accepted trade and every limit in the order they came, and works everything out again.
class ClientVolumes {
public:
    explicit ClientVolumes(int usualLimit) : usualLimit_(usualLimit) {}

    void setUsualLimit(int limit) { usualLimit_ = limit; }
    void setLimit(const std::string& client, int limit) { limits_.emplace_back(client, limit); }

    int limit(const std::string& client) const {
        int last = usualLimit_;
        for (const auto& [name, limit] : limits_) if (name == client) last = limit;
        return last;
    }
    int volume(const std::string& client) const {
        int sum = 0;
        for (const auto& [name, size] : trades_) if (name == client) sum += size;
        return sum;
    }
    bool trade(const std::string& client, int size) {
        if (volume(client) + size > limit(client)) return false;
        trades_.emplace_back(client, size);
        return true;
    }
    std::vector<std::string> clients() const {
        std::set<std::string> names;
        for (const auto& [name, size] : trades_) names.insert(name);
        return {names.begin(), names.end()};
    }
    int average() const {
        int sum = 0;
        for (const auto& [name, size] : trades_) sum += size;
        return sum / std::max(1, static_cast<int>(clients().size()));
    }

private:
    int usualLimit_;
    std::vector<std::pair<std::string, int>> limits_;
    std::vector<std::pair<std::string, int>> trades_;
};
