#pragma once

/// Limits how many strategies are starting at once.
class Slots {
public:
    explicit Slots(int limit) : limit_(limit) {}

    bool hasFree() const { return taken_ < limit_; }
    void take() { ++taken_; }
    void giveBack() { --taken_; }

private:
    int limit_;
    int taken_ = 0;
};
