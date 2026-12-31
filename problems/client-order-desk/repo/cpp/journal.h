#pragma once

#include <algorithm>
#include <string>
#include <vector>

/// The record of the day that we show to auditors and to clients.
class Journal {
public:
    void write(const std::string& client, const std::string& text) {
        lines_.push_back({client, std::to_string(lines_.size() + 1) + " " + text});
    }

    /// The client's last lines, oldest first.
    std::vector<std::string> latest(const std::string& client, int count) const {
        std::vector<std::string> result;
        for (auto line = lines_.rbegin(); line != lines_.rend() && std::ssize(result) < count; ++line) {
            if (line->client == client) result.push_back(line->text);
        }
        std::reverse(result.begin(), result.end());
        return result;
    }

private:
    struct Line {
        std::string client;
        std::string text;
    };

    std::vector<Line> lines_;
};
