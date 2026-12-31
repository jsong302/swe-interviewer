// stage: 1
// Cuts what has been read off the front of the text.
#include <algorithm>
#include <charconv>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace {

constexpr std::string_view start = "8=X1|";

struct Message {
    std::string_view body;
    std::size_t size;  // of the whole message
};

/** The number that `digits` spells, or nothing if it is not one to four digits. */
std::optional<int> number(std::string_view digits) {
    const bool allDigits = std::all_of(digits.begin(), digits.end(), [](char c) { return '0' <= c && c <= '9'; });
    if (digits.empty() || digits.size() > 4 || !allDigits) return std::nullopt;
    int value = 0;
    std::from_chars(digits.data(), digits.data() + digits.size(), value);
    return value;
}

/** The valid message at the front of `text`, if there is one. */
std::optional<Message> messageAtFront(std::string_view text) {
    constexpr std::size_t lengthAt = start.size() + 2;
    const std::size_t headerEnd = text.find('|', start.size());
    if (headerEnd == text.npos || text.substr(start.size(), 2) != "9=") return std::nullopt;
    const std::optional<int> length = number(text.substr(lengthAt, headerEnd - lengthAt));
    if (!length) return std::nullopt;

    const std::size_t bodyStart = headerEnd + 1, bodyEnd = bodyStart + *length;
    constexpr std::size_t trailerSize = std::string_view("10=000|").size();
    if (text.size() < bodyEnd + trailerSize) return std::nullopt;
    const std::string_view trailer = text.substr(bodyEnd, trailerSize);
    if (!trailer.starts_with("10=") || !trailer.ends_with('|')) return std::nullopt;
    int sum = 0;
    for (const char c : text.substr(0, bodyEnd)) sum += c;
    if (number(trailer.substr(3, 3)) != sum % 256) return std::nullopt;
    return Message{text.substr(bodyStart, *length), bodyEnd + trailerSize};
}

std::string describe(std::string_view body) {
    std::string line;
    std::string_view price = "-", size = "-";
    bool inEntry = false;
    const auto finishEntry = [&] {
        if (inEntry) line.append(" ").append(price).append(" ").append(size);
        price = size = "-";
    };
    while (!body.empty()) {
        const std::size_t equals = body.find('='), end = body.find('|');
        const std::string_view tag = body.substr(0, equals), value = body.substr(equals + 1, end - equals - 1);
        if (tag == "55") {
            line = value;
        } else if (tag == "269") {
            finishEntry();
            line.append(" ").append(value);
            inEntry = true;
        } else if (tag == "270") {
            price = value;
        } else if (tag == "271") {
            size = value;
        }
        body.remove_prefix(end + 1);
    }
    finishEntry();
    return line;
}

}  // namespace

std::vector<std::string> decode(const std::string& text) {
    std::vector<std::string> lines;
    std::string rest = text;
    while (true) {
        const std::size_t at = rest.find(start);
        if (at == rest.npos) return lines;
        rest = rest.substr(at);
        const std::optional<Message> message = messageAtFront(rest);
        if (message) lines.push_back(describe(message->body));
        rest = rest.substr(message ? message->size : 1);
    }
}
