#pragma once

/// What one symbol traded between two moments.
struct Bar {
    long long start;
    long long end;
    long long first;
    long long high;
    long long low;
    long long last;
    long long volume;
};
