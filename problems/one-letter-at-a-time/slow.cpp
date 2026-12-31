// stage: 1
// Finds the neighbours of a word by comparing it with all the words in the list.
#include <algorithm>
#include <cstddef>
#include <queue>
#include <string>
#include <unordered_map>
#include <vector>

namespace {

bool oneApart(const std::string& a, const std::string& b) {
    int different = 0;
    for (std::size_t i = 0; i < a.size(); ++i)
        if (a[i] != b[i]) ++different;
    return different == 1;
}

std::vector<std::string> neighbours(const std::string& word, const std::vector<std::string>& words) {
    std::vector<std::string> found;
    for (const std::string& other : words)
        if (oneApart(word, other)) found.push_back(other);
    return found;
}

}  // namespace

std::vector<std::string> chain(const std::string& start, const std::string& end, const std::vector<std::string>& words) {
    std::vector<std::string> known = words;
    if (std::find(words.begin(), words.end(), end) == words.end()) return {};
    if (std::find(words.begin(), words.end(), start) == words.end()) known.push_back(start);

    std::unordered_map<std::string, int> steps{{end, 0}};  // word -> fewest changes from there to `end`
    std::queue<std::string> waiting({end});
    while (!waiting.empty()) {
        const std::string word = waiting.front();
        waiting.pop();
        const int next = steps.at(word) + 1;
        for (const std::string& other : neighbours(word, known))
            if (steps.try_emplace(other, next).second) waiting.push(other);
    }
    if (!steps.contains(start)) return {};

    std::vector<std::string> best{start};
    for (int left = steps.at(start) - 1; left >= 0; --left) {
        std::string next;
        for (const std::string& word : neighbours(best.back(), known))
            if (steps.at(word) == left && (next.empty() || word < next)) next = word;
        best.push_back(next);
    }
    return best;
}
