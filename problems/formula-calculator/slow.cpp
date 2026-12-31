// stage: 3
#include <algorithm>
#include <cctype>
#include <cstddef>
#include <optional>
#include <string>
#include <unordered_map>

/** Keeps values between calls, and forgets all of them whenever a text changes. */
class Calculator {
public:
    void define(const std::string& name, const std::string& text) {
        texts_[name] = packed(text);
        values_.clear();
    }

    std::optional<long long> evaluate(const std::string& text) {
        const std::string all = packed(text);
        std::size_t at = 0;
        return sum(all, at);
    }

private:
    using Value = std::optional<long long>;

    static std::string packed(std::string text) {
        text.erase(std::remove(text.begin(), text.end(), ' '), text.end());
        return text;
    }

    Value sum(const std::string& text, std::size_t& at) {
        Value value = product(text, at);
        while (at < text.size() && (text[at] == '+' || text[at] == '-')) {
            const char op = text[at++];
            const Value other = product(text, at);
            if (!value || !other) value = std::nullopt;
            else value = op == '+' ? *value + *other : *value - *other;
        }
        return value;
    }

    Value product(const std::string& text, std::size_t& at) {
        Value value = atom(text, at);
        while (at < text.size() && (text[at] == '*' || text[at] == '/')) {
            const char op = text[at++];
            const Value other = atom(text, at);
            if (!value || !other || (op == '/' && *other == 0)) value = std::nullopt;
            else value = op == '*' ? *value * *other : *value / *other;
        }
        return value;
    }

    Value atom(const std::string& text, std::size_t& at) {
        const char c = text[at++];
        if (c == '(') {
            const Value value = sum(text, at);
            ++at;
            return value;
        }
        if (c == '+') return atom(text, at);
        if (c == '-') {
            const Value value = atom(text, at);
            return value ? Value{-*value} : Value{};
        }
        const std::size_t from = at - 1;
        while (at < text.size() && std::isalnum(static_cast<unsigned char>(text[at]))) ++at;
        const std::string word = text.substr(from, at - from);
        if (std::isdigit(static_cast<unsigned char>(c))) return std::stoll(word);
        const auto [known, fresh] = values_.try_emplace(word);
        Value& value = known->second;  // stays valid while other names are added
        if (fresh) {
            const auto found = texts_.find(word);
            std::size_t start = 0;
            if (found != texts_.end()) value = sum(found->second, start);
        }
        return value;
    }

    std::unordered_map<std::string, std::string> texts_;
    std::unordered_map<std::string, Value> values_;
};
