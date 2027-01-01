#pragma once

/// Counts the events of the night, so that two of them never have the same time.
class Clock {
public:
    long long tick() { return ++now_; }

private:
    long long now_ = 0;
};
