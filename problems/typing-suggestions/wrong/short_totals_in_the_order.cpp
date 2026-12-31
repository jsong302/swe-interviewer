// stage: 2
#include <algorithm>
#include <cstddef>
#include <set>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

class Suggestions {
public:
    Suggestions() = default;
    Suggestions(const Suggestions&) = delete;  // ranked_ points into phrases_
    Suggestions& operator=(const Suggestions&) = delete;

    void used(const std::string& phrase, long long times) { setTimes(phrase, phrases_[phrase].times + times); }

    std::vector<std::string> suggest(const std::string& start) const {
        const auto found = ranked_.find(start);
        if (found == ranked_.end()) return {};
        std::vector<std::string> shown;
        for (auto entry = found->second.begin(); entry != found->second.end() && shown.size() < kShown; ++entry)
            shown.push_back(*entry->second);
        return shown;
    }

    void reduce(const std::string& phrase, long long times) {
        setTimes(phrase, std::max(0LL, phrases_[phrase].times - times));
    }

    void block(const std::string& phrase) { change(phrase, [](Use& use) { use.blocked = true; }); }

    void unblock(const std::string& phrase) { change(phrase, [](Use& use) { use.blocked = false; }); }

private:
    static constexpr std::size_t kShown = 4;

    struct Use {
        long long times = 0;
        bool blocked = false;

        bool mayBeShown() const { return times > 0 && !blocked; }
    };

    using Entry = std::pair<unsigned, const std::string*>;  // how often it was used, and the phrase

    struct BestFirst {
        bool operator()(const Entry& a, const Entry& b) const {
            return a.first != b.first ? a.first > b.first : *a.second < *b.second;
        }
    };

    void setTimes(const std::string& phrase, long long times) {
        change(phrase, [times](Use& use) { use.times = times; });
    }

    /** Takes the phrase out of every ranking, edits it, and puts it back where it now belongs. */
    template <class Edit>
    void change(const std::string& phrase, Edit edit) {
        auto& [text, use] = *phrases_.try_emplace(phrase).first;
        if (use.mayBeShown())
            for (std::size_t length = 1; length <= text.size(); ++length)
                ranked_[text.substr(0, length)].erase({static_cast<unsigned>(use.times), &text});
        edit(use);
        if (use.mayBeShown())
            for (std::size_t length = 1; length <= text.size(); ++length)
                ranked_[text.substr(0, length)].insert({static_cast<unsigned>(use.times), &text});
    }

    std::unordered_map<std::string, Use> phrases_;  // its elements never move, so entries may point at the keys
    std::unordered_map<std::string, std::set<Entry, BestFirst>> ranked_;  // start -> all its phrases that may be shown
};
