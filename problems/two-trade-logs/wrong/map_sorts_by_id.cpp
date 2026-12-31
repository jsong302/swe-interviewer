// stage: 1
// A std::map walks its trades by id as text, so T10 comes before T2 and the order of the log is lost.
#include <algorithm>
#include <charconv>
#include <cstddef>
#include <map>
#include <queue>
#include <string>
#include <string_view>
#include <tuple>
#include <vector>

namespace {

/// Symbol, side, quantity and price: all that must be equal.
using Terms = std::tuple<std::string_view, char, long long, long long>;

/// The texts point into the log lines, which outlive every trade.
struct Trade {
    std::string_view id;
    long long time;  // ms since midnight
    Terms terms;
    bool matched = false;
};

std::vector<std::string_view> split(std::string_view line, char separator) {
    std::vector<std::string_view> fields;
    for (std::size_t end; (end = line.find(separator)) != std::string_view::npos; line.remove_prefix(end + 1)) {
        fields.push_back(line.substr(0, end));
    }
    fields.push_back(line);
    return fields;
}

long long number(std::string_view digits) {
    long long value = 0;
    std::from_chars(digits.data(), digits.data() + digits.size(), value);
    return value;
}

/// Reads HH:MM:SS.mmm.
long long clockMs(std::string_view text) {
    const long long minutes = number(text.substr(0, 2)) * 60 + number(text.substr(3, 2));
    return (minutes * 60 + number(text.substr(6, 2))) * 1000 + number(text.substr(9, 3));
}

/// The price in ten-thousandths, so that 101.5 and 101.5000 are equal.
long long priceUnits(std::string_view text) {
    const std::size_t point = std::min(text.find('.'), text.size());
    long long units = number(text.substr(0, point));
    for (std::size_t i = point + 1; i <= point + 4; ++i) units = units * 10 + (i < text.size() ? text[i] - '0' : 0);
    return units;
}

std::vector<Trade> readOurs(const std::vector<std::string>& lines) {
    std::map<std::string_view, Trade> byId;
    for (const std::string& line : lines) {
        const auto f = split(line, ' ');
        if (f[0] == "CANCEL") {
            byId.erase(f[1]);
        } else {
            byId[f[1]] = {f[1], clockMs(f[2]), {f[5], f[3].front(), number(f[4]), priceUnits(f[6])}};
        }
    }
    std::vector<Trade> trades;
    for (const auto& [id, trade] : byId) trades.push_back(trade);
    return trades;
}

std::vector<Trade> readBroker(const std::vector<std::string>& lines) {
    std::vector<Trade> trades;
    trades.reserve(lines.size());
    for (const std::string& line : lines) {
        const auto f = split(line, ',');
        trades.push_back({f[0], number(f[1]), {f[2], f[3].front(), number(f[4]), priceUnits(f[5])}});
    }
    return trades;
}

/// Earliest first. The sort is stable, so trades with equal times stay in log order.
std::vector<Trade*> byTime(std::vector<Trade>& trades) {
    std::vector<Trade*> sorted;
    sorted.reserve(trades.size());
    for (Trade& trade : trades) sorted.push_back(&trade);
    std::stable_sort(sorted.begin(), sorted.end(), [](const Trade* a, const Trade* b) { return a->time < b->time; });
    return sorted;
}

}  // namespace

std::vector<std::string> reconcile(const std::vector<std::string>& ours, const std::vector<std::string>& broker, long long tolerance) {
    std::vector<Trade> ourTrades = readOurs(ours);
    std::vector<Trade> brokerTrades = readBroker(broker);

    std::map<Terms, std::queue<Trade*>> waiting;  // broker trades not yet taken, earliest first
    for (Trade* trade : byTime(brokerTrades)) waiting[trade->terms].push(trade);

    for (Trade* trade : byTime(ourTrades)) {
        const auto found = waiting.find(trade->terms);
        if (found == waiting.end()) continue;
        auto& candidates = found->second;
        // Too early for this trade means too early for all later ones.
        while (!candidates.empty() && candidates.front()->time < trade->time - tolerance) candidates.pop();
        if (!candidates.empty() && candidates.front()->time <= trade->time + tolerance) {
            trade->matched = candidates.front()->matched = true;
            candidates.pop();
        }
    }

    std::vector<std::string> report;
    for (const Trade& trade : ourTrades)
        if (!trade.matched) report.push_back("MISSING " + std::string(trade.id));
    for (const Trade& trade : brokerTrades)
        if (!trade.matched) report.push_back("EXTRA " + std::string(trade.id));
    return report;
}
