// stage: 2
#include <algorithm>
#include <cstddef>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

/** Keeps the phrases of each start together, and looks through them for each question. */
class Suggestions {
public:
    void used(const std::string& text, long long times) {
        const auto [phrase, fresh] = times_.try_emplace(text, 0);
        phrase->second += times;
        if (!fresh) return;
        for (std::size_t length = 1; length <= text.size(); ++length) byStart_[text.substr(0, length)].push_back(&*phrase);
    }

    std::vector<std::string> suggest(const std::string& start) const {
        const auto found = byStart_.find(start);
        if (found == byStart_.end()) return {};
        std::vector<const Phrase*> best(std::min<std::size_t>(4, found->second.size()));
        std::partial_sort_copy(found->second.begin(), found->second.end(), best.begin(), best.end(),
                               [](const Phrase* a, const Phrase* b) {
                                   return a->second != b->second ? a->second > b->second : a->first < b->first;
                               });
        std::vector<std::string> shown;
        for (const Phrase* phrase : best) shown.push_back(phrase->first);
        return shown;
    }

private:
    using Phrase = std::pair<const std::string, long long>;

    std::unordered_map<std::string, long long> times_;
    std::unordered_map<std::string, std::vector<const Phrase*>> byStart_;
};
