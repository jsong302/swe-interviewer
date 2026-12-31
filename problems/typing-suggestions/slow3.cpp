// stage: 3
#include <algorithm>
#include <cstddef>
#include <string>
#include <unordered_map>
#include <vector>

/** Keeps the four best phrases of each start, and looks through all of its phrases when one of the four gets worse. */
class Suggestions {
public:
    Suggestions() = default;
    Suggestions(const Suggestions&) = delete;
    Suggestions& operator=(const Suggestions&) = delete;

    void used(const std::string& text, long long times) {
        phraseOf(text).times += times;
        better(text);
    }

    std::vector<std::string> suggest(const std::string& start) const {
        std::vector<std::string> shown;
        if (const auto found = starts_.find(start); found != starts_.end())
            for (const Phrase* phrase : found->second.best) shown.push_back(phrase->text);
        return shown;
    }

    void reduce(const std::string& text, long long times) {
        Phrase& phrase = phraseOf(text);
        phrase.times = std::max(0LL, phrase.times - times);
        worse(text);
    }

    void block(const std::string& text) {
        phraseOf(text).blocked = true;
        worse(text);
    }

    void unblock(const std::string& text) {
        phraseOf(text).blocked = false;
        better(text);
    }

private:
    struct Phrase {
        std::string text;
        long long times = 0;
        bool blocked = false;

        bool isShown() const { return times > 0 && !blocked; }
    };

    struct Start {
        std::vector<const Phrase*> all, best;
    };

    static bool isBetter(const Phrase* a, const Phrase* b) {
        return a->times != b->times ? a->times > b->times : a->text < b->text;
    }

    Phrase& phraseOf(const std::string& text) {
        const auto [found, fresh] = phrases_.try_emplace(text);
        if (fresh) {
            found->second.text = text;
            for (std::size_t length = 1; length <= text.size(); ++length)
                starts_[text.substr(0, length)].all.push_back(&found->second);
        }
        return found->second;
    }

    void better(const std::string& text) {
        const Phrase& phrase = phraseOf(text);
        if (!phrase.isShown()) return;
        for (std::size_t length = 1; length <= text.size(); ++length) {
            auto& best = starts_[text.substr(0, length)].best;
            if (std::find(best.begin(), best.end(), &phrase) == best.end()) best.push_back(&phrase);
            std::sort(best.begin(), best.end(), isBetter);
            if (best.size() > 4) best.pop_back();
        }
    }

    void worse(const std::string& text) {
        const Phrase& phrase = phraseOf(text);
        for (std::size_t length = 1; length <= text.size(); ++length) {
            Start& start = starts_[text.substr(0, length)];
            if (std::find(start.best.begin(), start.best.end(), &phrase) == start.best.end()) continue;
            start.best.clear();
            for (const Phrase* each : start.all) {
                if (!each->isShown() || (start.best.size() == 4 && !isBetter(each, start.best.back()))) continue;
                if (start.best.size() == 4) start.best.pop_back();
                start.best.insert(std::upper_bound(start.best.begin(), start.best.end(), each, isBetter), each);
            }
        }
    }

    std::unordered_map<std::string, Phrase> phrases_;
    std::unordered_map<std::string, Start> starts_;
};
