#pragma once

#include <optional>
#include <string>

/// What the vendor says a field is from a moment on. An empty value means no value of its own.
struct Fact {
    long long time;
    std::optional<std::string> value;
    int revision;
};
