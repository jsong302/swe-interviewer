// stage: 1
// Searches from the start and keeps the first way to each word, in the order in which letters are tried.
#include <algorithm>
#include <queue>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

std::vector<std::string> chain(const std::string& start, const std::string& end, const std::vector<std::string>& words) {
    std::unordered_set<std::string> unused(words.begin(), words.end());
    unused.erase(start);
    std::unordered_map<std::string, std::string> cameFrom;
    std::queue<std::string> waiting({start});
    while (!waiting.empty() && !cameFrom.contains(end)) {
        const std::string word = waiting.front();
        waiting.pop();
        std::string next = word;
        for (char& letter : next) {
            const char original = letter;
            for (letter = 'a'; letter <= 'z'; ++letter) {
                if (unused.erase(next) == 0) continue;
                cameFrom.emplace(next, word);
                waiting.push(next);
            }
            letter = original;
        }
    }
    if (!cameFrom.contains(end)) return {};
    std::vector<std::string> best{end};
    while (best.back() != start) best.push_back(cameFrom.at(best.back()));
    std::reverse(best.begin(), best.end());
    return best;
}
