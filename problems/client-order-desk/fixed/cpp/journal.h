#pragma once

#include <algorithm>
#include <string>
#include <unordered_map>
#include <vector>

/// The record of the day that we show to auditors and to clients.
class Journal {
public:
    void write(const std::string& client, const std::string& text) {
        lines_[client].push_back(std::to_string(++written_) + " " + text);
    }

    /// The client's last lines, oldest first.
    std::vector<std::string> latest(const std::string& client, int count) const {
        const auto found = lines_.find(client);
        if (found == lines_.end()) return {};
        const auto& all = found->second;
        return {all.end() - std::min<std::ptrdiff_t>(count, std::ssize(all)), all.end()};
    }

private:
    long long written_ = 0;
    std::unordered_map<std::string, std::vector<std::string>> lines_;  // by client
};
