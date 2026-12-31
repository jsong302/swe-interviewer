#include <cstddef>
#include <queue>
#include <string>
#include <unordered_map>
#include <vector>

namespace {

/// Finds the words that differ from a given word in at most one position.
class Neighbours {
public:
    void add(const std::string& word) {
        for (std::size_t i = 0; i < word.size(); ++i) alike_[without(word, i)].push_back(word);
    }

    template <typename Visit>
    void forEach(const std::string& word, Visit visit) const {
        for (std::size_t i = 0; i < word.size(); ++i)
            if (const auto group = alike_.find(without(word, i)); group != alike_.end())
                for (const std::string& neighbour : group->second) visit(neighbour);
    }

private:
    static std::string without(std::string word, std::size_t position) {
        word[position] = '*';
        return word;
    }

    std::unordered_map<std::string, std::vector<std::string>> alike_;  // word with one letter blanked out -> words that fit
};

}  // namespace

std::vector<std::string> chain(const std::string& start, const std::string& end, const std::vector<std::string>& words) {
    Neighbours neighbours;
    neighbours.add(start);
    bool endIsListed = false;
    for (const std::string& word : words) {
        if (word != start) neighbours.add(word);
        endIsListed = endIsListed || word == end;
    }
    if (!endIsListed) return {};

    std::unordered_map<std::string, int> steps{{end, 0}};  // word -> fewest changes from there to `end`
    std::queue<std::string> waiting({end});
    while (!waiting.empty() && !steps.contains(start)) {
        const std::string word = waiting.front();
        waiting.pop();
        const int next = steps.at(word) + 1;
        neighbours.forEach(word, [&](const std::string& neighbour) {
            if (steps.try_emplace(neighbour, next).second) waiting.push(neighbour);
        });
    }
    if (!steps.contains(start)) return {};

    std::vector<std::string> best{start};
    for (int left = steps.at(start) - 1; left >= 0; --left) {
        std::string next;  // the first in alphabetical order of all words that are one step closer
        neighbours.forEach(best.back(), [&](const std::string& word) {
            const auto found = steps.find(word);
            if (found != steps.end() && found->second == left && (next.empty() || word < next)) next = word;
        });
        best.push_back(next);
    }
    return best;
}
