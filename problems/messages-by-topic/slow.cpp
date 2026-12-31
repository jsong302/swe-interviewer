// stage: 2
#include <set>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

class MessageRouter {
public:
    void subscribe(const std::string& program, const std::string& pattern) { subscriptions_.emplace(levels(pattern), program); }

    bool unsubscribe(const std::string& program, const std::string& pattern) {
        return subscriptions_.erase({levels(pattern), program}) > 0;
    }

    std::vector<std::string> publish(const std::string& topic, const std::string& message) {
        const auto wanted = levels(topic);
        std::set<std::string> found;
        for (const auto& [pattern, program] : subscriptions_) {
            if (fits(pattern, wanted)) found.insert(program);
        }
        return {found.begin(), found.end()};
    }

private:
    using Levels = std::vector<std::string>;

    static Levels levels(const std::string& name) {
        Levels out;
        std::istringstream in(name);
        for (std::string level; std::getline(in, level, '.');) out.push_back(level);
        return out;
    }

    static bool fits(const Levels& pattern, const Levels& topic) {
        for (std::size_t i = 0; i < pattern.size(); i++) {
            if (i == topic.size()) return false;
            if (pattern[i] == ">") return true;
            if (pattern[i] != "*" && pattern[i] != topic[i]) return false;
        }
        return pattern.size() == topic.size();
    }

    std::set<std::pair<Levels, std::string>> subscriptions_;
};
