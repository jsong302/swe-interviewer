// stage: 1
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

namespace {

class Rules {
public:
    void add(const std::string& id, const std::string& pattern, const std::string& desk) {
        deskOf_[id] = desk;
        idsByPattern_[pattern].push_back(id);
    }

    void remove(const std::string& id) { deskOf_.erase(id); }

    std::string deskFor(const std::string& symbol) {
        std::optional<std::string> desk = newestDesk(symbol);
        std::string start = symbol.substr(0, symbol.size() - 1);
        while (!desk) {  // the most specific first
            desk = newestDesk(start + '*');
            if (start.empty()) break;
            start.pop_back();
        }
        return desk.value_or("-");
    }

private:
    /** The desk of the live rule with this pattern that was added last. */
    std::optional<std::string> newestDesk(const std::string& pattern) {
        const auto found = idsByPattern_.find(pattern);
        if (found == idsByPattern_.end()) return std::nullopt;
        std::vector<std::string>& ids = found->second;
        while (!ids.empty()) {
            if (const auto rule = deskOf_.find(ids.back()); rule != deskOf_.end()) return rule->second;
            ids.pop_back();
        }
        return std::nullopt;
    }

    std::unordered_map<std::string, std::string> deskOf_;  // live rules only, by id
    // The rule added last is at the back. Ended rules leave when they come to the back.
    std::unordered_map<std::string, std::vector<std::string>> idsByPattern_;
};

std::vector<std::string> split(const std::string& line) {
    std::vector<std::string> words;
    std::size_t from = 0;
    for (std::size_t space; (space = line.find(' ', from)) != line.npos; from = space + 1) {
        words.push_back(line.substr(from, space - from));
    }
    words.push_back(line.substr(from));
    return words;
}

}  // namespace

std::vector<std::string> desks(const std::vector<std::string>& lines) {
    Rules rules;
    std::vector<std::string> answers;
    for (const std::string& line : lines) {
        const std::vector<std::string> words = split(line);
        if (words[0] == "ADD") {
            rules.add(words[1], words[2], words[3]);
        } else if (words[0] == "REMOVE") {
            rules.remove(words[1]);
        } else {
            answers.push_back(rules.deskFor(words[1]));
        }
    }
    return answers;
}
