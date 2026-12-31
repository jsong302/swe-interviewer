#include <charconv>
#include <cstddef>
#include <optional>
#include <stdexcept>
#include <string>
#include <string_view>
#include <system_error>
#include <unordered_map>
#include <utility>
#include <vector>

class Log {
public:
    void write(const std::string&) {}
};

/** The parts of a text between the separators. There is always at least one, and any of them may be empty. */
inline std::vector<std::string> split(const std::string& text, char separator) {
    std::vector<std::string> parts;
    std::size_t start = 0;
    for (std::size_t end; (end = text.find(separator, start)) != std::string::npos; start = end + 1) {
        parts.push_back(text.substr(start, end - start));
    }
    parts.push_back(text.substr(start));
    return parts;
}

class TradeFeed {
public:
    explicit TradeFeed(Log& log) : log_(log) {}

    void onPiece(const std::string& piece) {
        std::vector<std::string> lines = split(rest_ + piece, '\n');
        if (!lines.back().empty()) {
            rest_ = std::move(lines.back());
            lines.pop_back();
        }
        try {
            for (const std::string& line : lines) {
                if (!line.empty()) onMessage(line);
            }
        } catch (const std::invalid_argument& e) {
            bad_++;
            log_.write(std::string("bad message: ") + e.what());
        }
    }

    void onMessage(const std::string& line) {
        const std::vector<std::string> f = split(line, '|');
        if (f.size() != 3) throw std::invalid_argument(line);
        const std::size_t dot = f[1].find('.');
        const std::string part = dot == std::string::npos ? "00" : (f[1].substr(dot + 1) + "00").substr(0, 2);
        const long long cents = wholeNumber(f[1].substr(0, dot)) * 100 + wholeNumber(part);
        const long long shares = wholeNumber(f[2]);
        last_[f[0]] = cents;
        volume_[f[0]] += shares;
    }

    std::optional<long long> last(const std::string& symbol) const {
        const auto found = last_.find(symbol);
        if (found == last_.end()) return std::nullopt;
        return found->second;
    }

    long long volume(const std::string& symbol) const {
        const auto found = volume_.find(symbol);
        return found == volume_.end() ? 0 : found->second;
    }

    long long bad() const { return bad_; }

private:
    /** Throws std::invalid_argument unless all of the text is one whole number. */
    static long long wholeNumber(std::string_view text);

    Log& log_;
    std::unordered_map<std::string, long long> last_;    // symbol -> last price in cents
    std::unordered_map<std::string, long long> volume_;  // symbol -> shares traded
    long long bad_ = 0;
    std::string rest_;
};

inline long long TradeFeed::wholeNumber(std::string_view text) {
    long long value = 0;
    const char* end = text.data() + text.size();
    const auto [stop, error] = std::from_chars(text.data(), end, value);
    if (error != std::errc() || stop != end) throw std::invalid_argument(std::string(text));
    return value;
}

class Harness {
public:
    void onPiece(const std::string& piece) { feed_.onPiece(piece); }

    std::optional<long long> last(const std::string& symbol) const { return feed_.last(symbol); }

    long long volume(const std::string& symbol) const { return feed_.volume(symbol); }

    long long bad() const { return feed_.bad(); }

private:
    Log log_;
    TradeFeed feed_{log_};
};
