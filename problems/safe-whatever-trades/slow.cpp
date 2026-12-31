// stage: 2
#include <algorithm>
#include <map>
#include <string>
#include <vector>

class LimitCheck {
public:
    LimitCheck(const std::map<std::string, long long>& limits, const std::map<std::string, long long>& positions) {
        for (const auto& [name, limit] : limits) symbols_[name].limit = limit;
        for (const auto& [name, position] : positions) symbols_[name].position = position;
    }

    void addGroup(const std::string& name, const std::vector<std::string>& members, long long limit) {
        groups_[name] = {members, limit};
        for (const auto& member : members) symbols_[member].groups.push_back(name);
    }

    long long worst(const std::string& name) const {
        const auto group = groups_.find(name);
        if (group == groups_.end()) return symbols_.at(name).worst();
        long long total = 0;
        for (const auto& member : group->second.members) total += symbols_.at(member).worst();
        return total;
    }

    bool send(long long id, const std::string& name, const std::string& side, long long size) {
        Symbol& symbol = symbols_[name];
        const long long before = symbol.worst();
        long long& open = side == "B" ? symbol.buys : symbol.sells;
        open += size;
        if (symbol.worst() <= before) return true;
        bool fits = symbol.worst() <= symbol.limit;
        for (const auto& group : symbol.groups) fits = fits && worst(group) <= groups_[group].limit;
        if (!fits) open -= size;
        return fits;
    }

private:
    struct Symbol {
        long long limit = 0, position = 0, buys = 0, sells = 0;
        std::vector<std::string> groups;

        long long worst() const { return std::max(position + buys, sells - position); }
    };

    struct Group {
        std::vector<std::string> members;
        long long limit = 0;
    };

    std::map<std::string, Symbol> symbols_;
    std::map<std::string, Group> groups_;
};
