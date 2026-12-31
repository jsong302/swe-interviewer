#include <cctype>
#include <cstddef>
#include <optional>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <variant>
#include <vector>

class Calculator {
public:
    std::optional<long long> evaluate(const std::string& text) { return run(stepsOf(text), nullptr); }

    void define(const std::string& name, const std::string& text) {
        forget(name);
        Formula& formula = formulas_[name];
        for (const Step& old : formula.steps)
            if (const auto* used = std::get_if<std::string>(&old)) formulas_[*used].users.erase(name);
        formula.steps = stepsOf(text);
    }

private:
    using Value = std::optional<long long>;
    using Step = std::variant<long long, std::string, char>;  // a number, a name, or an operator after its operands

    static constexpr char kSign = '~';  // a minus in front of a value, to tell it from the minus between two values

    struct Formula {
        std::vector<Step> steps;  // empty if the name was never defined
        bool known = false;       // was the value worked out since the last change?
        Value value;
        std::unordered_set<std::string> users;  // names whose value was worked out from this one
    };

    /** Drops the value of this name and every value that was worked out from it. */
    void forget(const std::string& name) {
        std::vector<std::string> waiting{name};
        while (!waiting.empty()) {
            Formula& formula = formulas_[waiting.back()];
            waiting.pop_back();
            if (!formula.known) continue;  // the values that use it are gone already
            formula.known = false;
            waiting.insert(waiting.end(), formula.users.begin(), formula.users.end());
            formula.users.clear();
        }
    }

    Value valueOf(const std::string& name) {
        Formula& formula = formulas_[name];  // stays valid while other names are added
        if (!formula.known) {
            formula.known = true;
            formula.value = std::nullopt;  // what a name sees if it leads back to itself, or was never defined
            if (!formula.steps.empty()) formula.value = run(formula.steps, &name);
        }
        return formula.value;
    }

    /** The value of these steps. `user` is the name they belong to, if any. */
    Value run(const std::vector<Step>& steps, const std::string* user) {
        std::vector<Value> stack;
        for (const Step& step : steps) {
            if (const auto* number = std::get_if<long long>(&step)) {
                stack.push_back(*number);
            } else if (const auto* name = std::get_if<std::string>(&step)) {
                if (user) formulas_[*name].users.insert(*user);
                stack.push_back(valueOf(*name));
            } else if (const char op = std::get<char>(step); op == kSign) {
                if (stack.back()) stack.back() = -*stack.back();
            } else {
                const Value right = stack.back();
                stack.pop_back();
                stack.back() = apply(op, stack.back(), right);
            }
        }
        return stack.back();
    }

    static Value apply(char op, Value left, Value right) {
        if (!left || !right) return std::nullopt;
        switch (op) {
            case '+': return *left + *right;
            case '-': return *left - *right;
            case '*': return *left * *right;
            default: return *right == 0 ? Value{} : Value{*left / *right};
        }
    }

    static int priority(char op) {
        switch (op) {
            case '(': return 0;  // so nothing in front of an open bracket is taken
            case '+':
            case '-': return 1;
            case kSign: return 3;
            default: return 2;
        }
    }

    static std::vector<Step> stepsOf(const std::string& text) {
        std::vector<Step> steps;
        std::vector<char> waiting;  // operators and open brackets
        const auto takeLast = [&] {
            steps.emplace_back(waiting.back());
            waiting.pop_back();
        };
        bool valueNext = true;
        for (std::size_t i = 0; i < text.size(); ++i) {
            const char c = text[i];
            if (std::isalnum(static_cast<unsigned char>(c))) {
                const std::size_t from = i;
                while (i + 1 < text.size() && std::isalnum(static_cast<unsigned char>(text[i + 1]))) ++i;
                std::string word = text.substr(from, i + 1 - from);
                if (std::isdigit(static_cast<unsigned char>(c))) steps.emplace_back(std::stoll(word));
                else steps.emplace_back(std::move(word));
                valueNext = false;
            } else if (c == '(') {
                waiting.push_back(c);
            } else if (c == ')') {
                while (waiting.back() != '(') takeLast();
                waiting.pop_back();
            } else if (c != ' ' && valueNext) {
                if (c == '-') waiting.push_back(kSign);
            } else if (c != ' ') {
                while (!waiting.empty() && priority(waiting.back()) >= priority(c)) takeLast();
                waiting.push_back(c);
                valueNext = true;
            }
        }
        while (!waiting.empty()) takeLast();
        return steps;
    }

    std::unordered_map<std::string, Formula> formulas_;  // every name that was defined or used in a text
};
