// stage: 2
#include <algorithm>
#include <map>
#include <string>
#include <utility>
#include <vector>

/** Keeps the phrases in alphabetical order, and looks at all that begin with the typed text. */
class Suggestions {
public:
    void used(const std::string& phrase, long long times) { times_[phrase] += times; }

    std::vector<std::string> suggest(const std::string& start) const {
        std::vector<std::pair<long long, std::string>> found;
        for (auto it = times_.lower_bound(start); it != times_.end() && it->first.compare(0, start.size(), start) == 0; ++it)
            found.emplace_back(-it->second, it->first);
        std::sort(found.begin(), found.end());
        std::vector<std::string> shown;
        for (std::size_t i = 0; i < found.size() && i < 4; ++i) shown.push_back(found[i].second);
        return shown;
    }

private:
    std::map<std::string, long long> times_;
};
